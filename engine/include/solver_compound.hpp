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
#include "solver_trans.hpp"

namespace cf {

// Compound solver: Substitution/Homophonic followed by Columnar Transposition
// (i.e. decrypts by undoing columnar transposition first, then applying substitution/homophonic map).
// Uses alternating joint parallel tempering across all islands!
inline SolveResult solve_compound(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();

    SolveResult res;
    res.family = job.family;
    res.lang = model.lang;
    res.expected_char_lp = model.mean_char_lp;
    res.seed = job.seed;

    std::vector<int32_t> clean;
    clean.reserve(job.tokens.size());
    for (int32_t t : job.tokens) if (t >= 0) clean.push_back(t);
    int L = static_cast<int>(clean.size());
    int V = job.vocab_size;
    int A = model.A;
    if (L == 0 || V == 0) {
        res.best_score = 0.0;
        res.best_score_per_char = 0.0;
        res.key_info = json::Value::make_object();
        return res;
    }

    std::vector<int> widths;
    if (job.key_len > 0) widths.push_back(std::min(job.key_len, L));
    else {
        for (int w = job.min_key_len; w <= std::min(job.max_key_len, L); ++w) widths.push_back(w);
    }
    if (widths.empty()) widths.push_back(std::min(6, L));

    bool is_mono = (V <= A);
    std::vector<int> sym_counts(static_cast<size_t>(V), 0);
    for (int32_t t : clean) ++sym_counts[static_cast<size_t>(t)];
    std::vector<int> active_syms;
    for (int s = 0; s < V; ++s) if (sym_counts[static_cast<size_t>(s)] > 0) active_syms.push_back(s);

    std::vector<int> pt_order(static_cast<size_t>(A));
    std::iota(pt_order.begin(), pt_order.end(), 0);
    std::sort(pt_order.begin(), pt_order.end(), [&](int a, int b) {
        return model.lp1[static_cast<size_t>(a)] > model.lp1[static_cast<size_t>(b)];
    });

    int n_threads = resolve_threads(job.threads);
    int islands_per_w = std::max(2, (job.islands > 0 ? job.islands : n_threads) / static_cast<int>(widths.size()));
    int total_tasks = static_cast<int>(widths.size()) * islands_per_w;
    n_threads = std::min(n_threads, total_tasks);
    res.threads_used = n_threads;
    res.islands_used = total_tasks;

    struct TaskOut {
        int width = 0;
        std::vector<int> perm;
        std::vector<int8_t> sub_map;
        std::vector<int8_t> pt;
        double score = -1e18;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<TaskOut> outs(static_cast<size_t>(total_tasks));
    auto temps = make_temp_ladder(job.replicas, job.t_max, job.t_min);
    std::atomic<int> next_task{0};

    auto worker = [&]() {
        std::vector<int32_t> untrans(static_cast<size_t>(L));
        std::vector<int8_t> pt_buf(static_cast<size_t>(L));

        auto decrypt_col_tokens = [&](const std::vector<int>& perm) {
            int W = static_cast<int>(perm.size());
            int full_rows = L / W;
            int rem = L % W;
            int offset = 0;
            for (int rank = 0; rank < W; ++rank) {
                int col = perm[static_cast<size_t>(rank)];
                int col_len = full_rows + (col < rem ? 1 : 0);
                for (int r = 0; r < col_len; ++r) {
                    untrans[static_cast<size_t>(r * W + col)] = clean[static_cast<size_t>(offset + r)];
                }
                offset += col_len;
            }
        };

        auto eval_joint = [&](const std::vector<int>& perm, const std::vector<int8_t>& smap) -> double {
            decrypt_col_tokens(perm);
            for (int i = 0; i < L; ++i) {
                pt_buf[static_cast<size_t>(i)] = smap[static_cast<size_t>(untrans[static_cast<size_t>(i)])];
            }
            return model.score_contiguous(pt_buf.data(), L);
        };

        while (true) {
            int tid = next_task.fetch_add(1);
            if (tid >= total_tasks) break;
            int W = widths[static_cast<size_t>(tid / islands_per_w)];
            Rng rng(job.seed ^ (static_cast<uint64_t>(tid + 1) * 0xA24BAED4963EE407ULL));

            struct Rep {
                std::vector<int> perm;
                std::vector<int8_t> smap;
                double score = -1e18;
            };
            int R = job.replicas;
            std::vector<Rep> reps(static_cast<size_t>(R));
            for (int r = 0; r < R; ++r) {
                reps[static_cast<size_t>(r)].perm.resize(static_cast<size_t>(W));
                std::iota(reps[static_cast<size_t>(r)].perm.begin(), reps[static_cast<size_t>(r)].perm.end(), 0);
                for (int i = W - 1; i > 0; --i) {
                    std::swap(reps[static_cast<size_t>(r)].perm[static_cast<size_t>(i)],
                              reps[static_cast<size_t>(r)].perm[static_cast<size_t>(rng.uniform_int(i + 1))]);
                }
                reps[static_cast<size_t>(r)].smap.assign(static_cast<size_t>(V), 0);
                if (is_mono) {
                    std::vector<int> syms = active_syms;
                    std::sort(syms.begin(), syms.end(), [&](int a, int b) { return sym_counts[static_cast<size_t>(a)] > sym_counts[static_cast<size_t>(b)]; });
                    std::vector<int> pts = pt_order;
                    if (r > 0) {
                        for (int k = 0; k < 6; ++k) {
                            int a = rng.uniform_int(A), b = rng.uniform_int(A);
                            std::swap(pts[static_cast<size_t>(a)], pts[static_cast<size_t>(b)]);
                        }
                    }
                    for (size_t i = 0; i < syms.size() && i < pts.size(); ++i) {
                        reps[static_cast<size_t>(r)].smap[static_cast<size_t>(syms[i])] = static_cast<int8_t>(pts[i]);
                    }
                } else {
                    for (int s : active_syms) {
                        reps[static_cast<size_t>(r)].smap[static_cast<size_t>(s)] = static_cast<int8_t>(rng.uniform_int(A));
                    }
                }
                reps[static_cast<size_t>(r)].score = eval_joint(reps[static_cast<size_t>(r)].perm, reps[static_cast<size_t>(r)].smap);
            }

            Rep best = reps[0];
            for (int r = 1; r < R; ++r) if (reps[static_cast<size_t>(r)].score > best.score) best = reps[static_cast<size_t>(r)];

            uint64_t evals = static_cast<uint64_t>(R);
            int steps = std::max(8000, job.steps / std::max(1, static_cast<int>(widths.size())));
            int trace_stride = (job.trace_points > 0 && tid == 0) ? std::max(1, steps / job.trace_points) : steps + 1;
            int n_act = static_cast<int>(active_syms.size());

            for (int step = 1; step <= steps; ++step) {
                for (int r = 0; r < R; ++r) {
                    auto& rep = reps[static_cast<size_t>(r)];
                    int move_kind = rng.uniform_int(100);
                    double sc = rep.score;
                    if (move_kind < 35) {
                        // Mutate transposition permutation
                        std::vector<int> cp = rep.perm;
                        trans_detail::mutate_perm(cp, rng);
                        ++evals;
                        sc = eval_joint(cp, rep.smap);
                        double d = sc - rep.score;
                        double T = temps[static_cast<size_t>(r)];
                        if (d >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(d / T))) {
                            rep.perm = std::move(cp);
                            rep.score = sc;
                            if (sc > best.score) best = rep;
                        }
                    } else if (n_act >= 2) {
                        // Mutate substitution map
                        std::vector<int8_t> cs = rep.smap;
                        if (is_mono || move_kind < 65) {
                            int i1 = rng.uniform_int(n_act);
                            int i2 = rng.uniform_int(n_act - 1);
                            if (i2 >= i1) ++i2;
                            std::swap(cs[static_cast<size_t>(active_syms[static_cast<size_t>(i1)])],
                                      cs[static_cast<size_t>(active_syms[static_cast<size_t>(i2)])]);
                        } else {
                            int s = active_syms[static_cast<size_t>(rng.uniform_int(n_act))];
                            cs[static_cast<size_t>(s)] = static_cast<int8_t>(rng.uniform_int(A));
                        }
                        ++evals;
                        sc = eval_joint(rep.perm, cs);
                        double d = sc - rep.score;
                        double T = temps[static_cast<size_t>(r)];
                        if (d >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(d / T))) {
                            rep.smap = std::move(cs);
                            rep.score = sc;
                            if (sc > best.score) best = rep;
                        }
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

            // Alternating polish (transposition 2-opt + substitution swaps)
            if (job.polish) {
                for (int pass = 0; pass < 3; ++pass) {
                    bool imp = false;
                    for (int i = 0; i < W; ++i) {
                        for (int j = i + 1; j < W; ++j) {
                            std::swap(best.perm[static_cast<size_t>(i)], best.perm[static_cast<size_t>(j)]);
                            ++evals;
                            double sc = eval_joint(best.perm, best.smap);
                            if (sc > best.score + 1e-6) { best.score = sc; imp = true; }
                            else std::swap(best.perm[static_cast<size_t>(i)], best.perm[static_cast<size_t>(j)]);
                        }
                    }
                    for (int i = 0; i < n_act; ++i) {
                        for (int j = i + 1; j < n_act; ++j) {
                            int s1 = active_syms[static_cast<size_t>(i)];
                            int s2 = active_syms[static_cast<size_t>(j)];
                            std::swap(best.smap[static_cast<size_t>(s1)], best.smap[static_cast<size_t>(s2)]);
                            ++evals;
                            double sc = eval_joint(best.perm, best.smap);
                            if (sc > best.score + 1e-6) { best.score = sc; imp = true; }
                            else std::swap(best.smap[static_cast<size_t>(s1)], best.smap[static_cast<size_t>(s2)]);
                        }
                    }
                    if (!imp) break;
                }
            }

            eval_joint(best.perm, best.smap);
            outs[static_cast<size_t>(tid)].width = W;
            outs[static_cast<size_t>(tid)].perm = std::move(best.perm);
            outs[static_cast<size_t>(tid)].sub_map = std::move(best.smap);
            outs[static_cast<size_t>(tid)].pt = pt_buf;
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
        ko.oval["width"] = json::Value::make_int(o.width);
        auto pa = json::Value::make_array();
        for (int x : o.perm) pa.aval.push_back(json::Value::make_int(x));
        ko.oval["perm"] = std::move(pa);
        auto mo = json::Value::make_object();
        for (int s : active_syms) {
            mo.oval[job.vocab_labels[static_cast<size_t>(s)]] =
                json::Value::make_str(std::string(1, model.idx_to_char(o.sub_map[static_cast<size_t>(s)])));
        }
        ko.oval["mapping"] = std::move(mo);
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
