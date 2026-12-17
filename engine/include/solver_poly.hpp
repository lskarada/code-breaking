#pragma once

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <string>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#include "cipher_io.hpp"
#include "ngram.hpp"
#include "rng.hpp"
#include "solver_common.hpp"

namespace cf {

namespace poly_detail {

enum class PolyMode {
    Vigenere,
    Beaufort,
    Variant,
    Porta,
    AutokeyVig,
    AutokeyBeau,
};

inline PolyMode parse_poly_mode(const std::string& s) {
    if (s == "beaufort") return PolyMode::Beaufort;
    if (s == "variant" || s == "variant_beaufort") return PolyMode::Variant;
    if (s == "porta" || s == "della_porta") return PolyMode::Porta;
    if (s == "autokey" || s == "autokey_vig") return PolyMode::AutokeyVig;
    if (s == "autokey_beau") return PolyMode::AutokeyBeau;
    return PolyMode::Vigenere;
}

inline bool is_autokey_mode(PolyMode m) {
    return m == PolyMode::AutokeyVig || m == PolyMode::AutokeyBeau;
}

inline int key_domain_size(PolyMode m, int A) {
    if (m == PolyMode::Porta && A == 26) return 13;
    return A;
}

inline int8_t decrypt_poly_char(int ct, int k, int A, PolyMode mode) {
    if (ct < 0) return PT_GAP;
    switch (mode) {
        case PolyMode::Beaufort:
        case PolyMode::AutokeyBeau:
            return static_cast<int8_t>(((k - ct) % A + A) % A);
        case PolyMode::Variant:
            return static_cast<int8_t>((ct + k) % A);
        case PolyMode::Porta: {
            if (A == 26) {
                int r = ((k % 13) + 13) % 13;
                if (ct < 13) return static_cast<int8_t>(13 + (ct + r) % 13);
                return static_cast<int8_t>(((ct - 13 - r) % 13 + 13) % 13);
            }
            return static_cast<int8_t>(((ct - k) % A + A) % A);
        }
        case PolyMode::Vigenere:
        case PolyMode::AutokeyVig:
        default:
            return static_cast<int8_t>(((ct - k) % A + A) % A);
    }
}

inline std::vector<int> detect_candidate_periods(const CipherJob& job) {
    if (job.period > 0) return {job.period};

    int min_p = std::max(1, job.min_period);
    int max_p = std::max(min_p, job.max_period);

    std::vector<std::pair<double, int>> scored;
    if (job.poly_reset_on_gap) {
        // Gap-respecting periodic IoC: column index resets to 0 after every -1 gap!
        for (int p = min_p; p <= max_p; ++p) {
            std::vector<std::unordered_map<int32_t, int>> col_counts(static_cast<size_t>(p));
            std::vector<int> col_n(static_cast<size_t>(p), 0);
            int idx = 0;
            for (int32_t t : job.tokens) {
                if (t < 0) {
                    idx = 0;
                    continue;
                }
                int col = idx % p;
                ++col_counts[static_cast<size_t>(col)][t];
                ++col_n[static_cast<size_t>(col)];
                ++idx;
            }
            double sum_ioc = 0.0;
            int valid = 0;
            for (int c = 0; c < p; ++c) {
                int cn = col_n[static_cast<size_t>(c)];
                if (cn > 1) {
                    double num = 0.0;
                    for (const auto& [_, cnt] : col_counts[static_cast<size_t>(c)]) {
                        num += static_cast<double>(cnt) * (cnt - 1);
                    }
                    sum_ioc += num / (static_cast<double>(cn) * (cn - 1.0));
                    ++valid;
                }
            }
            if (valid > 0) {
                scored.emplace_back(sum_ioc / valid, p);
            }
        }
    } else {
        auto prof = compute_profile(job.tokens, job.vocab_size);
        int lim = std::min(max_p, static_cast<int>(prof.periodic_ioc.size()) - 1);
        for (int p = min_p; p <= lim; ++p) {
            scored.emplace_back(prof.periodic_ioc[static_cast<size_t>(p)], p);
        }
    }

    std::sort(scored.begin(), scored.end(), [](const auto& a, const auto& b) {
        return a.first > b.first;
    });
    std::vector<int> out;
    const size_t cap = (max_p - min_p + 1 <= 12) ? static_cast<size_t>(max_p - min_p + 1) : 8;
    for (size_t i = 0; i < scored.size() && i < cap; ++i) {
        out.push_back(scored[i].second);
    }
    if (out.empty()) out.push_back(min_p);
    return out;
}

// Fast exact incremental delta when changing column `col` of periodic key[0..P-1]
struct PolyState {
    int P = 1;
    PolyMode mode = PolyMode::Vigenere;
    bool reset_on_gap = false;
    std::vector<int> key;                  // size P
    std::vector<int8_t> pt;                // size L
    std::vector<int> col_of;               // size L: active column index 0..P-1, or -1 for gap
    std::vector<std::vector<int>> col_pos; // size P -> positions in pt
    std::vector<uint32_t> stamp;
    uint32_t cur_stamp = 1;
    std::vector<int> dirty_j;
    double score = 0.0;

    void init(
        const NgramModel& model,
        const std::vector<int32_t>& tokens,
        int period,
        PolyMode m,
        bool gap_reset,
        const std::vector<int>& init_key) {
        P = period;
        mode = m;
        reset_on_gap = gap_reset;
        key = init_key;
        int L = static_cast<int>(tokens.size());
        pt.resize(static_cast<size_t>(L));
        col_of.assign(static_cast<size_t>(L), -1);
        col_pos.assign(static_cast<size_t>(P), {});
        stamp.assign(static_cast<size_t>(L + 4), 0);
        cur_stamp = 1;
        dirty_j.reserve(256);

        if (is_autokey_mode(mode)) {
            recompute_autokey(model, tokens);
            return;
        }

        int idx = 0;
        for (int i = 0; i < L; ++i) {
            if (tokens[static_cast<size_t>(i)] < 0) {
                pt[static_cast<size_t>(i)] = PT_GAP;
                if (reset_on_gap) idx = 0;
            } else {
                int c = idx % P;
                col_of[static_cast<size_t>(i)] = c;
                col_pos[static_cast<size_t>(c)].push_back(i);
                pt[static_cast<size_t>(i)] = decrypt_poly_char(
                    tokens[static_cast<size_t>(i)] % model.A, key[static_cast<size_t>(c)], model.A, mode);
                ++idx;
            }
        }
        score = model.score_full(pt.data(), L);
    }

    // Backwards-compatible overload for existing selftest calls
    void init(const NgramModel& model, const std::vector<int32_t>& tokens, int period, bool beaufort, const std::vector<int>& init_key) {
        init(model, tokens, period, beaufort ? PolyMode::Beaufort : PolyMode::Vigenere, false, init_key);
    }

    double recompute_autokey(const NgramModel& model, const std::vector<int32_t>& tokens) {
        const int L = static_cast<int>(tokens.size());
        std::vector<int> seg_pt;
        seg_pt.reserve(static_cast<size_t>(L));
        for (int i = 0; i < L; ++i) {
            int32_t t = tokens[static_cast<size_t>(i)];
            if (t < 0) {
                pt[static_cast<size_t>(i)] = PT_GAP;
                seg_pt.clear();
            } else {
                int sidx = static_cast<int>(seg_pt.size());
                int kv = (sidx < P) ? key[static_cast<size_t>(sidx)] : seg_pt[static_cast<size_t>(sidx - P)];
                int8_t p = decrypt_poly_char(t % model.A, kv, model.A, mode);
                pt[static_cast<size_t>(i)] = p;
                seg_pt.push_back(p);
            }
        }
        score = model.score_full(pt.data(), L);
        return score;
    }

    // Single-pass incremental column delta.
    // If leave_mutated == true, leaves `pt` mutated (NOT `key`/`score`) so caller can commit in O(1)
    // or call rollback_col(). Eliminates redundant 2x work on accepted moves!
    double eval_col_delta(
        const NgramModel& model,
        const std::vector<int32_t>& tokens,
        int col,
        int new_k,
        bool commit,
        bool leave_mutated = false) {
        if (is_autokey_mode(mode)) {
            int old_k = key[static_cast<size_t>(col)];
            double old_sc = score;
            key[static_cast<size_t>(col)] = new_k;
            double new_sc = recompute_autokey(model, tokens);
            if (!commit && !leave_mutated) {
                key[static_cast<size_t>(col)] = old_k;
                recompute_autokey(model, tokens);
            } else if (!commit && leave_mutated) {
                key[static_cast<size_t>(col)] = old_k;
                score = old_sc;
            }
            return new_sc - old_sc;
        }

        ++cur_stamp;
        if (cur_stamp == 0) {
            std::fill(stamp.begin(), stamp.end(), 0);
            cur_stamp = 1;
        }
        dirty_j.clear();
        const int L = static_cast<int>(pt.size());
        const auto& positions = col_pos[static_cast<size_t>(col)];
        for (int p : positions) {
            int j_end = std::min(L - 1, p + 3);
            for (int j = p; j <= j_end; ++j) {
                if (stamp[static_cast<size_t>(j)] != cur_stamp) {
                    stamp[static_cast<size_t>(j)] = cur_stamp;
                    dirty_j.push_back(j);
                }
            }
        }
        double old_part = 0.0;
        for (int j : dirty_j) old_part += model.term_at(pt.data(), j);

        int old_k = key[static_cast<size_t>(col)];
        for (int p : positions) {
            pt[static_cast<size_t>(p)] = decrypt_poly_char(tokens[static_cast<size_t>(p)] % model.A, new_k, model.A, mode);
        }
        double new_part = 0.0;
        for (int j : dirty_j) new_part += model.term_at(pt.data(), j);

        if (commit) {
            key[static_cast<size_t>(col)] = new_k;
            score += (new_part - old_part);
        } else if (!leave_mutated) {
            for (int p : positions) {
                pt[static_cast<size_t>(p)] = decrypt_poly_char(tokens[static_cast<size_t>(p)] % model.A, old_k, model.A, mode);
            }
        }
        return new_part - old_part;
    }

    inline void rollback_col(const NgramModel& model, const std::vector<int32_t>& tokens, int col) {
        if (is_autokey_mode(mode)) {
            recompute_autokey(model, tokens);
            return;
        }
        int old_k = key[static_cast<size_t>(col)];
        for (int p : col_pos[static_cast<size_t>(col)]) {
            pt[static_cast<size_t>(p)] = decrypt_poly_char(tokens[static_cast<size_t>(p)] % model.A, old_k, model.A, mode);
        }
    }
};

// Best unigram warm-start key for periodic Vigenere / Beaufort / Variant / Porta
inline std::vector<int> unigram_warm_key(
    const NgramModel& model,
    const std::vector<int32_t>& tokens,
    int P,
    PolyMode mode,
    bool reset_on_gap) {
    const int K = key_domain_size(mode, model.A);
    std::vector<int> key(static_cast<size_t>(P), 0);
    std::vector<std::vector<int>> col_counts(static_cast<size_t>(P), std::vector<int>(static_cast<size_t>(model.A), 0));
    int idx = 0;
    for (int32_t t : tokens) {
        if (t < 0) {
            if (reset_on_gap || is_autokey_mode(mode)) idx = 0;
            continue;
        }
        if (is_autokey_mode(mode) && idx >= P) {
            ++idx;
            continue;
        }
        ++col_counts[static_cast<size_t>(idx % P)][static_cast<size_t>(t % model.A)];
        ++idx;
    }
    for (int c = 0; c < P; ++c) {
        double best_s = -1e18;
        int best_k = 0;
        for (int k = 0; k < K; ++k) {
            double s = 0.0;
            for (int ct = 0; ct < model.A; ++ct) {
                int cnt = col_counts[static_cast<size_t>(c)][static_cast<size_t>(ct)];
                if (cnt > 0) {
                    int8_t pt = decrypt_poly_char(ct, k, model.A, mode);
                    s += cnt * model.lp1[static_cast<size_t>(pt)];
                }
            }
            if (s > best_s) {
                best_s = s;
                best_k = k;
            }
        }
        key[static_cast<size_t>(c)] = best_k;
    }
    return key;
}

} // namespace poly_detail

inline SolveResult solve_polyalpha(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();
    poly_detail::PolyMode mode = poly_detail::parse_poly_mode(job.poly_mode);
    const int K = poly_detail::key_domain_size(mode, model.A);

    SolveResult res;
    res.family = job.family;
    res.lang = model.lang;
    res.expected_char_lp = model.mean_char_lp;
    res.seed = job.seed;

    int active_tokens = 0;
    for (int32_t t : job.tokens) if (t >= 0) ++active_tokens;
    if (active_tokens == 0) {
        res.best_score = 0.0;
        res.best_score_per_char = 0.0;
        res.key_info = json::Value::make_object();
        return res;
    }

    std::vector<int> periods;
    if (poly_detail::is_autokey_mode(mode) && job.period <= 0) {
        int lim = std::min(job.max_period, 12);
        for (int p = std::max(1, job.min_period); p <= lim; ++p) periods.push_back(p);
    } else {
        periods = poly_detail::detect_candidate_periods(job);
    }

    int n_threads = resolve_threads(job.threads);
    int islands_per_p = std::max(2, (job.islands > 0 ? job.islands : n_threads) / static_cast<int>(periods.size()));
    int total_tasks = static_cast<int>(periods.size()) * islands_per_p;
    n_threads = std::min(n_threads, total_tasks);
    res.threads_used = n_threads;
    res.islands_used = total_tasks;

    struct TaskOut {
        int period = 1;
        std::vector<int> key;
        std::vector<int8_t> pt;
        double score = -1e18;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<TaskOut> outs(static_cast<size_t>(total_tasks));
    auto temps = make_temp_ladder(job.replicas, job.t_max, job.t_min);
    std::atomic<int> next_task{0};

    auto worker = [&]() {
        while (true) {
            int tid = next_task.fetch_add(1);
            if (tid >= total_tasks) break;
            int P = periods[static_cast<size_t>(tid / islands_per_p)];
            int sub = tid % islands_per_p;

            Rng rng(job.seed ^ (static_cast<uint64_t>(tid + 1) * 0xBF58476D1CE4E5B9ULL));
            auto warm = poly_detail::unigram_warm_key(model, job.tokens, P, mode, job.poly_reset_on_gap);

            int R = job.replicas;
            std::vector<poly_detail::PolyState> reps(static_cast<size_t>(R));
            for (int r = 0; r < R; ++r) {
                std::vector<int> k = warm;
                if (sub > 0 || r > 0) {
                    int muts = (sub % 2 == 1 && r > 0) ? P : std::max(1, P / 2);
                    for (int m = 0; m < muts; ++m) {
                        k[static_cast<size_t>(rng.uniform_int(P))] = rng.uniform_int(K);
                    }
                }
                reps[static_cast<size_t>(r)].init(model, job.tokens, P, mode, job.poly_reset_on_gap, k);
            }

            poly_detail::PolyState best = reps[0];
            for (int r = 1; r < R; ++r) {
                if (reps[static_cast<size_t>(r)].score > best.score) best = reps[static_cast<size_t>(r)];
            }

            uint64_t evals = 0;
            int step_cap = poly_detail::is_autokey_mode(mode) ? std::max(1200, P * 600) : std::max(2500, P * 4000);
            int steps = std::min(job.steps, step_cap);
            int trace_stride = (job.trace_points > 0 && tid == 0) ? std::max(1, steps / job.trace_points) : steps + 1;

            for (int step = 1; step <= steps; ++step) {
                for (int r = 0; r < R; ++r) {
                    auto& st = reps[static_cast<size_t>(r)];
                    int col = rng.uniform_int(P);
                    int old_k = st.key[static_cast<size_t>(col)];
                    int new_k = rng.uniform_int(K - 1);
                    if (new_k >= old_k) ++new_k;
                    ++evals;
                    double delta = st.eval_col_delta(model, job.tokens, col, new_k, false, true);
                    double T = temps[static_cast<size_t>(r)];
                    if (delta >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(delta / T))) {
                        st.key[static_cast<size_t>(col)] = new_k;
                        st.score += delta;
                        if (st.score > best.score) best = st;
                    } else {
                        st.rollback_col(model, job.tokens, col);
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
                    outs[0].trace.push_back(TracePoint{step, static_cast<int64_t>(evals), best.score, best.score / active_tokens});
                }
            }

            // Exhaustive greedy coordinate polish over columns
            if (job.polish) {
                for (int pass = 0; pass < 6; ++pass) {
                    bool imp = false;
                    for (int col = 0; col < P; ++col) {
                        double best_d = 0.0;
                        int best_k = best.key[static_cast<size_t>(col)];
                        for (int k = 0; k < K; ++k) {
                            if (k == best.key[static_cast<size_t>(col)]) continue;
                            ++evals;
                            double d = best.eval_col_delta(model, job.tokens, col, k, false, false);
                            if (d > best_d + 1e-6) {
                                best_d = d;
                                best_k = k;
                            }
                        }
                        if (best_k != best.key[static_cast<size_t>(col)]) {
                            best.eval_col_delta(model, job.tokens, col, best_k, true, false);
                            imp = true;
                        }
                    }
                    if (!imp) break;
                }
            }
            best.score = model.score_full(best.pt.data(), static_cast<int>(best.pt.size()));
            outs[static_cast<size_t>(tid)].period = P;
            outs[static_cast<size_t>(tid)].key = std::move(best.key);
            outs[static_cast<size_t>(tid)].pt = std::move(best.pt);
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
        ko.oval["period"] = json::Value::make_int(o.period);
        ko.oval["poly_mode"] = json::Value::make_str(job.poly_mode);
        ko.oval["poly_reset_on_gap"] = json::Value::make_bool(job.poly_reset_on_gap);
        std::string ks;
        auto sarr = json::Value::make_array();
        auto parr = json::Value::make_array();
        for (int k : o.key) {
            if (mode == poly_detail::PolyMode::Porta && model.A == 26) {
                char c1 = static_cast<char>('A' + 2 * k);
                char c2 = static_cast<char>('A' + 2 * k + 1);
                ks.push_back(c1);
                std::string pair_s;
                pair_s.push_back(c1);
                pair_s.push_back(c2);
                parr.aval.push_back(json::Value::make_str(pair_s));
            } else {
                ks.push_back(model.idx_to_char(k));
            }
            sarr.aval.push_back(json::Value::make_int(k));
        }
        ko.oval["key_string"] = json::Value::make_str(ks);
        ko.oval["shifts"] = std::move(sarr);
        if (mode == poly_detail::PolyMode::Porta && model.A == 26) {
            ko.oval["porta_pairs"] = std::move(parr);
        }
        return ko;
    };

    const auto& win = outs[static_cast<size_t>(order[0])];
    res.best_score = win.score;
    res.best_score_per_char = win.score / active_tokens;
    res.plaintext = model.decode_string(win.pt.data(), static_cast<int>(win.pt.size()), true);
    res.key_info = make_key_json(win);
    res.position_residuals = model.residuals(win.pt.data(), static_cast<int>(win.pt.size()));
    res.trace = std::move(outs[0].trace);

    std::unordered_set<std::string> seen;
    for (int idx : order) {
        const auto& o = outs[static_cast<size_t>(idx)];
        std::string pt = model.decode_string(o.pt.data(), static_cast<int>(o.pt.size()), true);
        if (seen.insert(pt).second) {
            CandidateSolution c;
            c.score = o.score;
            c.score_per_char = o.score / active_tokens;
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
