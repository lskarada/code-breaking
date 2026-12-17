#pragma once

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>

#include "cipher_io.hpp"
#include "ngram.hpp"
#include "rng.hpp"
#include "solver_common.hpp"

namespace cf {

namespace trans_detail {

// Standard columnar transposition decryption:
// Encryption writes plaintext row-by-row into W columns, then reads columns in order perm[0], perm[1], ...
// (where perm[rank] = col_index).
// Decryption slices ciphertext into column lengths (first L%W columns have full_rows+1 chars, rest have full_rows)
// and reconstructs row-by-row plaintext!
inline void decrypt_columnar(
    const std::vector<int8_t>& ct,
    const std::vector<int>& perm,
    std::vector<int8_t>& out) {
    const int L = static_cast<int>(ct.size());
    const int W = static_cast<int>(perm.size());
    out.resize(static_cast<size_t>(L));
    if (L == 0 || W <= 0) return;

    const int full_rows = L / W;
    const int rem = L % W;
    int offset = 0;
    for (int rank = 0; rank < W; ++rank) {
        int col = perm[static_cast<size_t>(rank)];
        int col_len = full_rows + (col < rem ? 1 : 0);
        for (int r = 0; r < col_len; ++r) {
            out[static_cast<size_t>(r * W + col)] = ct[static_cast<size_t>(offset + r)];
        }
        offset += col_len;
    }
}

inline void mutate_perm(std::vector<int>& perm, Rng& rng) {
    int W = static_cast<int>(perm.size());
    if (W < 2) return;
    int move = rng.uniform_int(100);
    if (move < 55) {
        // Swap two columns
        int a = rng.uniform_int(W);
        int b = rng.uniform_int(W - 1);
        if (b >= a) ++b;
        std::swap(perm[static_cast<size_t>(a)], perm[static_cast<size_t>(b)]);
    } else if (move < 85 && W >= 3) {
        // Slide contiguous block to new position (huge barrier jumper for columnar!)
        int a = rng.uniform_int(W);
        int max_len = std::min(W - a, std::max(1, W / 2));
        int blen = 1 + rng.uniform_int(max_len);
        std::vector<int> block(perm.begin() + a, perm.begin() + a + blen);
        perm.erase(perm.begin() + a, perm.begin() + a + blen);
        int ins = rng.uniform_int(static_cast<int>(perm.size()) + 1);
        perm.insert(perm.begin() + ins, block.begin(), block.end());
    } else {
        // Reverse sub-segment
        int a = rng.uniform_int(W);
        int b = rng.uniform_int(W);
        if (a > b) std::swap(a, b);
        if (a == b && b + 1 < W) ++b;
        std::reverse(perm.begin() + a, perm.begin() + b + 1);
    }
}

} // namespace trans_detail

inline SolveResult solve_transposition(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();
    bool is_double = (job.family == "double_transposition");

    SolveResult res;
    res.family = job.family;
    res.lang = model.lang;
    res.expected_char_lp = model.mean_char_lp;
    res.seed = job.seed;

    std::vector<int8_t> ct;
    ct.reserve(job.tokens.size());
    for (int32_t t : job.tokens) {
        if (t >= 0) ct.push_back(static_cast<int8_t>(t % model.A));
    }
    int L = static_cast<int>(ct.size());
    if (L == 0) {
        res.best_score = 0.0;
        res.best_score_per_char = 0.0;
        res.key_info = json::Value::make_object();
        return res;
    }

    struct WidthPair { int w1; int w2; };
    std::vector<WidthPair> widths;
    if (!is_double) {
        if (job.key_len > 0) {
            widths.push_back({std::min(job.key_len, L), 0});
        } else {
            for (int w = job.min_key_len; w <= std::min(job.max_key_len, L); ++w) {
                widths.push_back({w, 0});
            }
        }
    } else {
        int w1_lo = job.key_len > 0 ? job.key_len : job.min_key_len;
        int w1_hi = job.key_len > 0 ? job.key_len : std::min(job.max_key_len, L);
        int w2_lo = job.key_len_2 > 0 ? job.key_len_2 : w1_lo;
        int w2_hi = job.key_len_2 > 0 ? job.key_len_2 : w1_hi;
        for (int w1 = w1_lo; w1 <= w1_hi; ++w1) {
            for (int w2 = w2_lo; w2 <= w2_hi; ++w2) {
                widths.push_back({w1, w2});
            }
        }
    }
    if (widths.empty()) widths.push_back({std::min(4, L), 0});

    int n_threads = resolve_threads(job.threads);
    int islands_per_w = std::max(1, (job.islands > 0 ? job.islands : n_threads) / std::max(1, static_cast<int>(widths.size())));
    if (widths.size() == 1) islands_per_w = std::max(islands_per_w, n_threads);
    int total_tasks = static_cast<int>(widths.size()) * islands_per_w;
    n_threads = std::min(n_threads, total_tasks);
    res.threads_used = n_threads;
    res.islands_used = total_tasks;

    struct TaskOut {
        WidthPair wp{};
        std::vector<int> p1, p2;
        std::vector<int8_t> pt;
        double score = -1e18;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<TaskOut> outs(static_cast<size_t>(total_tasks));
    auto temps = make_temp_ladder(job.replicas, job.t_max, job.t_min);
    std::atomic<int> next_task{0};

    auto worker = [&]() {
        std::vector<int8_t> mid(static_cast<size_t>(L));
        std::vector<int8_t> buf(static_cast<size_t>(L));
        while (true) {
            int tid = next_task.fetch_add(1);
            if (tid >= total_tasks) break;
            WidthPair wp = widths[static_cast<size_t>(tid / islands_per_w)];
            Rng rng(job.seed ^ (static_cast<uint64_t>(tid + 1) * 0x94D049BB133111EBULL));

            auto eval_state = [&](const std::vector<int>& p1, const std::vector<int>& p2) -> double {
                if (!is_double) {
                    trans_detail::decrypt_columnar(ct, p1, buf);
                } else {
                    // Undo second transposition (p2) then first transposition (p1)
                    trans_detail::decrypt_columnar(ct, p2, mid);
                    trans_detail::decrypt_columnar(mid, p1, buf);
                }
                return model.score_contiguous(buf.data(), L);
            };

            struct Rep {
                std::vector<int> p1, p2;
                double score = -1e18;
            };
            int R = job.replicas;
            std::vector<Rep> reps(static_cast<size_t>(R));
            for (int r = 0; r < R; ++r) {
                reps[static_cast<size_t>(r)].p1.resize(static_cast<size_t>(wp.w1));
                std::iota(reps[static_cast<size_t>(r)].p1.begin(), reps[static_cast<size_t>(r)].p1.end(), 0);
                for (int i = wp.w1 - 1; i > 0; --i) {
                    std::swap(reps[static_cast<size_t>(r)].p1[static_cast<size_t>(i)],
                              reps[static_cast<size_t>(r)].p1[static_cast<size_t>(rng.uniform_int(i + 1))]);
                }
                if (is_double) {
                    reps[static_cast<size_t>(r)].p2.resize(static_cast<size_t>(wp.w2));
                    std::iota(reps[static_cast<size_t>(r)].p2.begin(), reps[static_cast<size_t>(r)].p2.end(), 0);
                    for (int i = wp.w2 - 1; i > 0; --i) {
                        std::swap(reps[static_cast<size_t>(r)].p2[static_cast<size_t>(i)],
                                  reps[static_cast<size_t>(r)].p2[static_cast<size_t>(rng.uniform_int(i + 1))]);
                    }
                }
                reps[static_cast<size_t>(r)].score = eval_state(reps[static_cast<size_t>(r)].p1, reps[static_cast<size_t>(r)].p2);
            }

            Rep best = reps[0];
            for (int r = 1; r < R; ++r) {
                if (reps[static_cast<size_t>(r)].score > best.score) best = reps[static_cast<size_t>(r)];
            }

            uint64_t evals = static_cast<uint64_t>(R);
            int steps = std::max(4000, job.steps / std::max(1, static_cast<int>(widths.size())));
            int trace_stride = (job.trace_points > 0 && tid == 0) ? std::max(1, steps / job.trace_points) : steps + 1;
            auto deadline = (job.time_budget_ms > 0)
                                ? (t0 + std::chrono::milliseconds(job.time_budget_ms))
                                : std::chrono::steady_clock::time_point::max();

            for (int step = 1; step <= steps; ++step) {
                if (job.time_budget_ms > 0 && (step & 1023) == 0 &&
                    std::chrono::steady_clock::now() >= deadline) {
                    break;
                }
                for (int r = 0; r < R; ++r) {
                    auto& rep = reps[static_cast<size_t>(r)];
                    std::vector<int> c1 = rep.p1;
                    std::vector<int> c2 = rep.p2;
                    if (!is_double || rng.uniform_int(2) == 0) {
                        trans_detail::mutate_perm(c1, rng);
                    } else {
                        trans_detail::mutate_perm(c2, rng);
                    }
                    ++evals;
                    double sc = eval_state(c1, c2);
                    double delta = sc - rep.score;
                    double T = temps[static_cast<size_t>(r)];
                    if (delta >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(delta / T))) {
                        rep.p1 = std::move(c1);
                        rep.p2 = std::move(c2);
                        rep.score = sc;
                        if (sc > best.score) best = rep;
                    }
                }
                if (R > 1 && (step % job.swap_interval) == 0) {
                    int par = (step / job.swap_interval) & 1;
                    for (int r = par; r + 1 < R; r += 2) {
                        double e1 = reps[static_cast<size_t>(r)].score;
                        double e2 = reps[static_cast<size_t>(r + 1)].score;
                        double bd = (1.0 / temps[static_cast<size_t>(r)]) - (1.0 / temps[static_cast<size_t>(r + 1)]);
                        double la = bd * (e2 - e1);
                        if (la >= 0.0 || rng.uniform_f64() < std::exp(la)) {
                            std::swap(reps[static_cast<size_t>(r)], reps[static_cast<size_t>(r + 1)]);
                        }
                    }
                }
                if (tid == 0 && (step % trace_stride == 0 || step == steps)) {
                    outs[0].trace.push_back(TracePoint{step, static_cast<int64_t>(evals), best.score, best.score / L});
                }
            }

            // Greedy 2-opt swap + single-element reinsertion polish
            if (job.polish) {
                auto polish_one = [&](std::vector<int>& p, bool first) {
                    int W = static_cast<int>(p.size());
                    for (int pass = 0; pass < 4; ++pass) {
                        bool imp = false;
                        for (int i = 0; i < W; ++i) {
                            for (int j = i + 1; j < W; ++j) {
                                std::swap(p[static_cast<size_t>(i)], p[static_cast<size_t>(j)]);
                                ++evals;
                                double sc = first ? eval_state(p, best.p2) : eval_state(best.p1, p);
                                if (sc > best.score + 1e-6) {
                                    best.score = sc;
                                    imp = true;
                                } else {
                                    std::swap(p[static_cast<size_t>(i)], p[static_cast<size_t>(j)]);
                                }
                            }
                        }
                        if (!imp) break;
                    }
                };
                polish_one(best.p1, true);
                if (is_double) polish_one(best.p2, false);
            }

            eval_state(best.p1, best.p2);
            outs[static_cast<size_t>(tid)].wp = wp;
            outs[static_cast<size_t>(tid)].p1 = std::move(best.p1);
            outs[static_cast<size_t>(tid)].p2 = std::move(best.p2);
            outs[static_cast<size_t>(tid)].pt = buf;
            outs[static_cast<size_t>(tid)].score = best.score;
            outs[static_cast<size_t>(tid)].evals = evals;
        }
    };

    std::vector<std::thread> pool;
    for (int t = 0; t < n_threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    std::vector<int> order(static_cast<size_t>(total_tasks));
    std::iota(order.begin(), order.end(), 0);
    for (const auto& o : outs) res.total_evals += o.evals;
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
        return outs[static_cast<size_t>(a)].score > outs[static_cast<size_t>(b)].score;
    });

    auto make_key_json = [&](const TaskOut& o) {
        auto ko = json::Value::make_object();
        ko.oval["width"] = json::Value::make_int(o.wp.w1);
        auto a1 = json::Value::make_array();
        for (int x : o.p1) a1.aval.push_back(json::Value::make_int(x));
        ko.oval["perm"] = std::move(a1);
        if (is_double) {
            ko.oval["width_2"] = json::Value::make_int(o.wp.w2);
            auto a2 = json::Value::make_array();
            for (int x : o.p2) a2.aval.push_back(json::Value::make_int(x));
            ko.oval["perm_2"] = std::move(a2);
        }
        return ko;
    };

    const auto& win = outs[static_cast<size_t>(order[0])];
    res.best_score = win.score;
    res.best_score_per_char = win.score / L;
    res.plaintext = model.decode_string(win.pt.data(), L, true);
    res.key_info = make_key_json(win);
    res.position_residuals = model.residuals(win.pt.data(), L);
    res.trace = std::move(outs[0].trace);

    std::unordered_set<std::string> seen;
    for (int idx : order) {
        const auto& o = outs[static_cast<size_t>(idx)];
        std::string pt = model.decode_string(o.pt.data(), L, true);
        if (seen.insert(pt).second) {
            CandidateSolution c;
            c.score = o.score;
            c.score_per_char = o.score / L;
            c.plaintext = std::move(pt);
            c.key_info = make_key_json(o);
            res.top_k.push_back(std::move(c));
            if (static_cast<int>(res.top_k.size()) >= job.top_k) break;
        }
    }

    auto t1 = std::chrono::steady_clock::now();
    res.elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    res.evals_per_sec = res.elapsed_ms > 0.0 ? (res.total_evals * 1000.0 / res.elapsed_ms) : 0.0;
    return res;
}

} // namespace cf
