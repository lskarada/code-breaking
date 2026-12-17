#pragma once

#include <algorithm>
#include <array>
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

namespace syl_detail {

struct CandEntry {
    std::string label;           // "NULL", "E", "CH", "CHE", ...
    std::vector<int8_t> chars;   // empty for NULL, length 1..6 otherwise
    int len = 0;                 // 0, 1, 2, ...
    bool is_multi = false;       // len >= 2
};

struct SylContext {
    const NgramModel& model;
    const CipherJob& job;
    int L = 0;
    int active_tokens = 0;
    int V = 0;
    int A = 26;
    bool allow_nulls = false;
    int max_null_tokens = 0;
    int max_multi_syms = 0;
    double null_cost = -2.85;
    double expand_credit = 1.40;
    double syl_type_pen = 2.50;
    double uni_kl_weight = 0.45;

    std::vector<CandEntry> cands; // 0 = NULL, 1..A = single letters, A+1..C-1 = multi-char syllables
    int C = 0;
    int first_multi = 0;

    std::vector<int> sym_counts;
    std::vector<int> unpinned_syms;
    std::vector<int> top_unpinned_syms; // up to 16 highest-frequency unpinned symbols
    std::vector<uint8_t> is_pinned;
    std::vector<int> pinned_cand; // -1 if unpinned, else index into cands

    std::array<double, 27> target_p1{};
    std::array<double, 27> log_target_p1{};
    std::vector<double> log_lut;

    SylContext(const NgramModel& m, const CipherJob& j)
        : model(m), job(j), L(static_cast<int>(j.tokens.size())), V(j.vocab_size), A(m.A) {
        allow_nulls = j.allow_nulls;
        sym_counts.assign(static_cast<size_t>(V), 0);
        for (int32_t t : j.tokens) {
            if (t >= 0 && t < V) {
                ++sym_counts[static_cast<size_t>(t)];
                ++active_tokens;
            }
        }

        // Build candidate list: 0 = NULL, 1..A = single letters, then domain strings + top model bigrams/trigrams
        cands.push_back(CandEntry{"NULL", {}, 0, false});
        std::unordered_set<std::string> seen;
        seen.insert("NULL");

        for (int a = 0; a < A; ++a) {
            std::string s(1, m.idx_to_char(a));
            cands.push_back(CandEntry{s, {static_cast<int8_t>(a)}, 1, false});
            seen.insert(s);
        }
        first_multi = static_cast<int>(cands.size());

        // User-supplied domain syllables/nomenclators (e.g. CHE, NON, PER, PAPA)
        for (const std::string& raw : j.candidate_strings) {
            std::vector<int8_t> chs;
            std::string norm;
            for (char ch : raw) {
                int idx = m.char_to_idx(ch);
                if (idx >= 0) {
                    chs.push_back(static_cast<int8_t>(idx));
                    norm.push_back(m.idx_to_char(idx));
                }
            }
            if (chs.size() >= 2 && chs.size() <= 6 && seen.insert(norm).second) {
                cands.push_back(CandEntry{norm, std::move(chs), static_cast<int>(norm.size()), true});
            }
        }

        // Mine top language bigrams (~80%) and trigrams (~20%) directly from loaded .ngm model
        if (j.max_syllables > 0) {
            int n_bi = (j.max_syllables * 4 + 4) / 5;
            int n_tri = std::max(0, j.max_syllables - n_bi);

            std::vector<std::pair<double, int>> bi_scores;
            bi_scores.reserve(static_cast<size_t>(A * A));
            for (int a = 0; a < A; ++a) {
                for (int b = 0; b < A; ++b) {
                    double lp = static_cast<double>(m.lp1[static_cast<size_t>(a)]) +
                                static_cast<double>(m.lp2[static_cast<size_t>(a * A + b)]);
                    bi_scores.emplace_back(lp, a * A + b);
                }
            }
            std::sort(bi_scores.begin(), bi_scores.end(), [](const auto& x, const auto& y) {
                return x.first > y.first;
            });
            int added_bi = 0;
            for (const auto& [_, code] : bi_scores) {
                if (added_bi >= n_bi) break;
                int a = code / A;
                int b = code % A;
                std::string s;
                s.push_back(m.idx_to_char(a));
                s.push_back(m.idx_to_char(b));
                if (seen.insert(s).second) {
                    cands.push_back(CandEntry{s, {static_cast<int8_t>(a), static_cast<int8_t>(b)}, 2, true});
                    ++added_bi;
                }
            }

            if (n_tri > 0) {
                std::vector<std::pair<double, int>> tri_scores;
                tri_scores.reserve(static_cast<size_t>(A * A * A));
                for (int a = 0; a < A; ++a) {
                    double lpa = static_cast<double>(m.lp1[static_cast<size_t>(a)]);
                    for (int b = 0; b < A; ++b) {
                        double lpab = lpa + static_cast<double>(m.lp2[static_cast<size_t>(a * A + b)]);
                        if (lpab < -8.0) continue; // fast prune rare prefixes
                        int ab = a * A + b;
                        for (int c = 0; c < A; ++c) {
                            double lp = lpab + static_cast<double>(m.lp3[static_cast<size_t>(ab * A + c)]);
                            tri_scores.emplace_back(lp, ab * A + c);
                        }
                    }
                }
                std::sort(tri_scores.begin(), tri_scores.end(), [](const auto& x, const auto& y) {
                    return x.first > y.first;
                });
                int added_tri = 0;
                for (const auto& [_, code] : tri_scores) {
                    if (added_tri >= n_tri) break;
                    int c = code % A;
                    int ab = code / A;
                    int a = ab / A;
                    int b = ab % A;
                    std::string s;
                    s.push_back(m.idx_to_char(a));
                    s.push_back(m.idx_to_char(b));
                    s.push_back(m.idx_to_char(c));
                    if (seen.insert(s).second) {
                        cands.push_back(CandEntry{
                            s,
                            {static_cast<int8_t>(a), static_cast<int8_t>(b), static_cast<int8_t>(c)},
                            3,
                            true});
                        ++added_tri;
                    }
                }
            }
        }
        C = static_cast<int>(cands.size());

        // Resolve pins (single letters 0..A-1 -> cand pt+1; PT_NULL (-2) -> cand 0)
        is_pinned.assign(static_cast<size_t>(V), 0);
        pinned_cand.assign(static_cast<size_t>(V), -1);
        for (const auto& [sym, pt] : j.pinned_map) {
            if (sym < 0 || sym >= V) continue;
            if (pt == PT_NULL) {
                is_pinned[static_cast<size_t>(sym)] = 1;
                pinned_cand[static_cast<size_t>(sym)] = 0;
            } else if (pt >= 0 && pt < A) {
                is_pinned[static_cast<size_t>(sym)] = 1;
                pinned_cand[static_cast<size_t>(sym)] = pt + 1;
            }
        }
        int active_vocab = 0;
        for (int s = 0; s < V; ++s) {
            if (sym_counts[static_cast<size_t>(s)] > 0) ++active_vocab;
            if (!is_pinned[static_cast<size_t>(s)] && sym_counts[static_cast<size_t>(s)] > 0) {
                unpinned_syms.push_back(s);
            }
        }
        top_unpinned_syms = unpinned_syms;
        std::sort(top_unpinned_syms.begin(), top_unpinned_syms.end(), [&](int a, int b) {
            return sym_counts[static_cast<size_t>(a)] > sym_counts[static_cast<size_t>(b)];
        });
        if (top_unpinned_syms.size() > 16) top_unpinned_syms.resize(16);

        max_null_tokens = std::max(0, static_cast<int>(std::round(active_tokens * j.max_null_fraction)));
        max_multi_syms = std::max(1, static_cast<int>(std::round(active_vocab * j.max_syllable_fraction)));
        null_cost = (j.null_cost_override < 0.0f)
                        ? static_cast<double>(j.null_cost_override)
                        : std::min(-2.85, static_cast<double>(m.mean_char_lp) - 0.85);
        expand_credit = std::max(0.0, (-static_cast<double>(m.mean_char_lp)) - static_cast<double>(j.expand_credit_margin));
        syl_type_pen = std::max(0.0, static_cast<double>(j.syllable_type_penalty));
        uni_kl_weight = (j.unigram_kl_weight >= 0.0f) ? static_cast<double>(j.unigram_kl_weight) : 0.45;

        double sum_p = 0.0;
        for (int a = 0; a < A; ++a) {
            target_p1[static_cast<size_t>(a)] = std::exp(static_cast<double>(m.lp1[static_cast<size_t>(a)]));
            sum_p += target_p1[static_cast<size_t>(a)];
        }
        for (int a = 0; a < A; ++a) {
            target_p1[static_cast<size_t>(a)] /= sum_p;
            log_target_p1[static_cast<size_t>(a)] = std::log(std::max(1e-9, target_p1[static_cast<size_t>(a)]));
        }

        // Max possible expanded length is 6 * L
        log_lut.resize(static_cast<size_t>(L * 6 + 8));
        for (size_t k = 0; k < log_lut.size(); ++k) {
            log_lut[k] = std::log(static_cast<double>(k) + 0.5);
        }
    }

    inline double null_penalty(int n_nulls) const {
        if (n_nulls <= 0) return 0.0;
        double pen = static_cast<double>(n_nulls) * null_cost;
        if (n_nulls > max_null_tokens) {
            pen -= 5.0 * static_cast<double>(n_nulls - max_null_tokens);
        }
        return pen;
    }

    inline double multi_sym_penalty(int n_multi_syms) const {
        if (n_multi_syms <= 0) return 0.0;
        double pen = -syl_type_pen * static_cast<double>(n_multi_syms);
        if (n_multi_syms > max_multi_syms) {
            pen -= 8.0 * static_cast<double>(n_multi_syms - max_multi_syms);
        }
        return pen;
    }

    inline double unigram_penalty(const std::array<int, 27>& pt_counts, int n_letters) const {
        if (uni_kl_weight <= 0.0 || n_letters <= 0) return 0.0;
        const double denom = static_cast<double>(n_letters) + 0.5 * static_cast<double>(A);
        const double inv_denom = 1.0 / denom;
        const double log_denom = std::log(denom);
        double jeffreys = 0.0;
        for (int a = 0; a < A; ++a) {
            int cnt = pt_counts[static_cast<size_t>(a)];
            double q = (static_cast<double>(cnt) + 0.5) * inv_denom;
            double log_q = log_lut[static_cast<size_t>(cnt)] - log_denom;
            double p = target_p1[static_cast<size_t>(a)];
            double log_p = log_target_p1[static_cast<size_t>(a)];
            jeffreys += (q - p) * (log_q - log_p);
        }
        return -uni_kl_weight * static_cast<double>(n_letters) * jeffreys;
    }
};

struct SylState {
    std::vector<int> sym_to_cand; // size V: index in [0..C-1]
    std::vector<int8_t> expanded; // decoded stream with PT_GAP sentinels
    int expanded_len = 0;
    int expanded_letters = 0;
    int null_count = 0;
    int multi_sym_types = 0;
    double ngram_score = 0.0;
    double uni_score = 0.0;
    double total_score = -1e18;

    void init_buffers(const SylContext& ctx) {
        sym_to_cand.assign(static_cast<size_t>(ctx.V), 1);
        expanded.resize(static_cast<size_t>(ctx.L * 6 + 4));
    }

    // Exact full evaluation (zero heap allocation, zero incremental drift)
    double evaluate_into(const SylContext& ctx, std::vector<int8_t>& buf, int& out_len, int& out_letters, int& out_nulls, int& out_multi, double& out_ng, double& out_uni) const {
        out_len = 0;
        out_letters = 0;
        out_nulls = 0;
        std::array<int, 27> counts{};

        for (int i = 0; i < ctx.L; ++i) {
            int32_t t = ctx.job.tokens[static_cast<size_t>(i)];
            if (t < 0) {
                buf[static_cast<size_t>(out_len++)] = PT_GAP;
                continue;
            }
            const auto& ce = ctx.cands[static_cast<size_t>(sym_to_cand[static_cast<size_t>(t)])];
            if (ce.len == 0) {
                ++out_nulls;
            } else {
                for (int8_t ch : ce.chars) {
                    buf[static_cast<size_t>(out_len++)] = ch;
                    ++counts[static_cast<size_t>(ch)];
                    ++out_letters;
                }
            }
        }

        out_multi = 0;
        for (int s = 0; s < ctx.V; ++s) {
            if (ctx.sym_counts[static_cast<size_t>(s)] > 0 &&
                ctx.cands[static_cast<size_t>(sym_to_cand[static_cast<size_t>(s)])].is_multi) {
                ++out_multi;
            }
        }

        out_ng = ctx.model.score_full(buf.data(), out_len);
        out_uni = ctx.unigram_penalty(counts, out_letters);
        int active_non_null = ctx.active_tokens - out_nulls;
        int extra_chars = std::max(0, out_letters - active_non_null);
        return out_ng + ctx.expand_credit * static_cast<double>(extra_chars) +
               ctx.null_penalty(out_nulls) + ctx.multi_sym_penalty(out_multi) + out_uni;
    }

    double recompute_full(const SylContext& ctx) {
        total_score = evaluate_into(ctx, expanded, expanded_len, expanded_letters, null_count, multi_sym_types, ngram_score, uni_score);
        return total_score;
    }
};

inline void init_state(const SylContext& ctx, SylState& st, Rng& rng, int /*island_idx*/) {
    st.init_buffers(ctx);
    for (int s = 0; s < ctx.V; ++s) {
        if (ctx.is_pinned[static_cast<size_t>(s)]) {
            st.sym_to_cand[static_cast<size_t>(s)] = ctx.pinned_cand[static_cast<size_t>(s)];
        }
    }

    std::vector<double> cdf(static_cast<size_t>(ctx.A), 0.0);
    double acc = 0.0;
    for (int a = 0; a < ctx.A; ++a) {
        acc += ctx.target_p1[static_cast<size_t>(a)];
        cdf[static_cast<size_t>(a)] = acc;
    }

    // Start purely in the single-letter manifold so the core letter skeleton locks cleanly
    // before multi-char syllable expansions unlock!
    for (int s : ctx.unpinned_syms) {
        double u = rng.uniform_f64();
        int chosen = ctx.A - 1;
        for (int a = 0; a < ctx.A; ++a) {
            if (u <= cdf[static_cast<size_t>(a)]) {
                chosen = a;
                break;
            }
        }
        st.sym_to_cand[static_cast<size_t>(s)] = chosen + 1;
    }
    st.recompute_full(ctx);
}

inline uint64_t step_replica(
    const SylContext& ctx,
    SylState& st,
    double temp,
    bool allow_multi,
    Rng& rng,
    std::vector<int8_t>& scratch) {
    const int n_unp = static_cast<int>(ctx.unpinned_syms.size());
    if (n_unp == 0) return 0;

    auto accept = [&](double delta) -> bool {
        if (delta >= 0.0) return true;
        if (temp <= 1e-9) return false;
        return rng.uniform_f64() < std::exp(delta / temp);
    };

    auto try_eval = [&]() -> bool {
        int el = 0, elet = 0, nc = 0, mc = 0;
        double ng = 0.0, uni = 0.0;
        double cand_sc = st.evaluate_into(ctx, scratch, el, elet, nc, mc, ng, uni);
        if (accept(cand_sc - st.total_score)) {
            st.expanded.swap(scratch);
            st.expanded_len = el;
            st.expanded_letters = elet;
            st.null_count = nc;
            st.multi_sym_types = mc;
            st.ngram_score = ng;
            st.uni_score = uni;
            st.total_score = cand_sc;
            return true;
        }
        return false;
    };

    int r = rng.uniform_int(100);
    const bool has_multi = allow_multi && (ctx.C > ctx.first_multi);

    // 1) NULL toggle (10% when allow_nulls)
    if (ctx.allow_nulls && r < 10) {
        int s = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
        int orig = st.sym_to_cand[static_cast<size_t>(s)];
        int cand = (orig == 0) ? (1 + rng.uniform_int(ctx.A)) : 0;
        st.sym_to_cand[static_cast<size_t>(s)] = cand;
        if (!try_eval()) st.sym_to_cand[static_cast<size_t>(s)] = orig;
        return 1;
    }

    // 2) Single-letter reassignment (46%, or 74% during Phase 1 single-letter skeleton warmup)
    if (r < 56 || (!has_multi && r < 78)) {
        int s = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
        int orig = st.sym_to_cand[static_cast<size_t>(s)];
        int cand = 1 + rng.uniform_int(ctx.A);
        if (cand == orig) cand = 1 + (cand % ctx.A);
        st.sym_to_cand[static_cast<size_t>(s)] = cand;
        if (!try_eval()) st.sym_to_cand[static_cast<size_t>(s)] = orig;
        return 1;
    }

    // 3) Syllable / multi-char assignment (22% in Phase 2)
    if (has_multi && r < 78) {
        int s = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
        int orig = st.sym_to_cand[static_cast<size_t>(s)];
        int cand = ctx.first_multi + rng.uniform_int(ctx.C - ctx.first_multi);
        if (cand == orig) cand = 1 + rng.uniform_int(ctx.A);
        st.sym_to_cand[static_cast<size_t>(s)] = cand;
        if (!try_eval()) st.sym_to_cand[static_cast<size_t>(s)] = orig;
        return 1;
    }

    // 4) Two-symbol swap (14%, half biased to top-16 high-frequency symbols to break vowel-inversion basins)
    if (r < 92 && n_unp >= 2) {
        int s1, s2;
        int n_top = static_cast<int>(ctx.top_unpinned_syms.size());
        if (n_top >= 2 && (r & 1)) {
            int i1 = rng.uniform_int(n_top);
            int i2 = rng.uniform_int(n_top - 1);
            if (i2 >= i1) ++i2;
            s1 = ctx.top_unpinned_syms[static_cast<size_t>(i1)];
            s2 = ctx.top_unpinned_syms[static_cast<size_t>(i2)];
        } else {
            int i1 = rng.uniform_int(n_unp);
            int i2 = rng.uniform_int(n_unp - 1);
            if (i2 >= i1) ++i2;
            s1 = ctx.unpinned_syms[static_cast<size_t>(i1)];
            s2 = ctx.unpinned_syms[static_cast<size_t>(i2)];
        }
        int c1 = st.sym_to_cand[static_cast<size_t>(s1)];
        int c2 = st.sym_to_cand[static_cast<size_t>(s2)];
        if (c1 == c2) return 0;
        st.sym_to_cand[static_cast<size_t>(s1)] = c2;
        st.sym_to_cand[static_cast<size_t>(s2)] = c1;
        if (!try_eval()) {
            st.sym_to_cand[static_cast<size_t>(s1)] = c1;
            st.sym_to_cand[static_cast<size_t>(s2)] = c2;
        }
        return 1;
    }

    // 5) Single-letter class swap (8%)
    int la = 1 + rng.uniform_int(ctx.A);
    int lb = 1 + rng.uniform_int(ctx.A - 1);
    if (lb >= la) ++lb;
    bool touched = false;
    for (int s : ctx.unpinned_syms) {
        if (st.sym_to_cand[static_cast<size_t>(s)] == la) {
            st.sym_to_cand[static_cast<size_t>(s)] = lb;
            touched = true;
        } else if (st.sym_to_cand[static_cast<size_t>(s)] == lb) {
            st.sym_to_cand[static_cast<size_t>(s)] = la;
            touched = true;
        }
    }
    if (!touched) return 0;
    if (!try_eval()) {
        for (int s : ctx.unpinned_syms) {
            if (st.sym_to_cand[static_cast<size_t>(s)] == la) st.sym_to_cand[static_cast<size_t>(s)] = lb;
            else if (st.sym_to_cand[static_cast<size_t>(s)] == lb) st.sym_to_cand[static_cast<size_t>(s)] = la;
        }
    }
    return 1;
}

inline uint64_t greedy_polish(const SylContext& ctx, SylState& st, std::vector<int8_t>& scratch) {
    uint64_t evals = 0;
    for (int pass = 0; pass < 4; ++pass) {
        bool improved = false;
        for (int s : ctx.unpinned_syms) {
            int orig = st.sym_to_cand[static_cast<size_t>(s)];
            int best_c = orig;
            double best_sc = st.total_score;
            int start_c = ctx.allow_nulls ? 0 : 1;
            for (int c = start_c; c < ctx.C; ++c) {
                if (c == orig) continue;
                st.sym_to_cand[static_cast<size_t>(s)] = c;
                int el = 0, elet = 0, nc = 0, mc = 0;
                double ng = 0.0, uni = 0.0;
                ++evals;
                double sc = st.evaluate_into(ctx, scratch, el, elet, nc, mc, ng, uni);
                if (sc > best_sc + 1e-6) {
                    best_sc = sc;
                    best_c = c;
                }
            }
            st.sym_to_cand[static_cast<size_t>(s)] = best_c;
            if (best_c != orig) {
                st.recompute_full(ctx);
                improved = true;
            }
        }
        // Pairwise swap sweep over top-16 highest-frequency symbols to escape homophone/vowel inversions
        int n_top = static_cast<int>(ctx.top_unpinned_syms.size());
        for (int i = 0; i < n_top; ++i) {
            for (int j = i + 1; j < n_top; ++j) {
                int s1 = ctx.top_unpinned_syms[static_cast<size_t>(i)];
                int s2 = ctx.top_unpinned_syms[static_cast<size_t>(j)];
                int c1 = st.sym_to_cand[static_cast<size_t>(s1)];
                int c2 = st.sym_to_cand[static_cast<size_t>(s2)];
                if (c1 == c2) continue;
                st.sym_to_cand[static_cast<size_t>(s1)] = c2;
                st.sym_to_cand[static_cast<size_t>(s2)] = c1;
                int el = 0, elet = 0, nc = 0, mc = 0;
                double ng = 0.0, uni = 0.0;
                ++evals;
                double sc = st.evaluate_into(ctx, scratch, el, elet, nc, mc, ng, uni);
                if (sc > st.total_score + 1e-6) {
                    st.recompute_full(ctx);
                    improved = true;
                } else {
                    st.sym_to_cand[static_cast<size_t>(s1)] = c1;
                    st.sym_to_cand[static_cast<size_t>(s2)] = c2;
                }
            }
        }
        if (!improved) break;
    }
    return evals;
}

inline json::Value build_syl_key_json(const SylContext& ctx, const SylState& st) {
    auto key_obj = json::Value::make_object();
    auto map_obj = json::Value::make_object();
    auto null_arr = json::Value::make_array();
    auto syl_obj = json::Value::make_object();
    for (int s = 0; s < ctx.V; ++s) {
        if (ctx.sym_counts[static_cast<size_t>(s)] == 0 && !ctx.is_pinned[static_cast<size_t>(s)]) continue;
        const std::string& lbl = ctx.job.vocab_labels[static_cast<size_t>(s)];
        const auto& ce = ctx.cands[static_cast<size_t>(st.sym_to_cand[static_cast<size_t>(s)])];
        map_obj.oval[lbl] = json::Value::make_str(ce.label);
        if (ce.len == 0) {
            null_arr.aval.push_back(json::Value::make_str(lbl));
        } else if (ce.is_multi) {
            syl_obj.oval[lbl] = json::Value::make_str(ce.label);
        }
    }
    key_obj.oval["mapping"] = std::move(map_obj);
    key_obj.oval["null_symbols"] = std::move(null_arr);
    key_obj.oval["syllable_symbols"] = std::move(syl_obj);
    key_obj.oval["expansion_ratio"] = json::Value::make_num(
        static_cast<double>(st.expanded_letters) / std::max(1, ctx.active_tokens - st.null_count));
    return key_obj;
}

} // namespace syl_detail

inline SolveResult solve_syllabary(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();
    syl_detail::SylContext ctx(model, job);

    SolveResult res;
    res.family = job.family;
    res.lang = model.lang;
    res.expected_char_lp = model.mean_char_lp;
    res.seed = job.seed;

    if (ctx.active_tokens == 0) {
        res.best_score = 0.0;
        res.best_score_per_char = 0.0;
        res.key_info = json::Value::make_object();
        return res;
    }

    int n_threads = resolve_threads(job.threads);
    int n_islands = job.islands > 0 ? job.islands : n_threads;
    n_threads = std::min(n_threads, n_islands);
    res.threads_used = n_threads;
    res.islands_used = n_islands;

    struct IslandOut {
        syl_detail::SylState best_state;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<IslandOut> island_outs(static_cast<size_t>(n_islands));

    auto temps = make_temp_ladder(job.replicas, job.t_max, job.t_min);
    std::atomic<int> next_island{0};

    auto worker = [&]() {
        std::vector<int8_t> scratch(static_cast<size_t>(ctx.L * 6 + 4));
        while (true) {
            int isl = next_island.fetch_add(1);
            if (isl >= n_islands) break;

            Rng rng(job.seed ^ (static_cast<uint64_t>(isl + 1) * 0xD1B54A32D192ED03ULL));
            int R = job.replicas;
            std::vector<syl_detail::SylState> reps(static_cast<size_t>(R));
            for (int r = 0; r < R; ++r) {
                syl_detail::init_state(ctx, reps[static_cast<size_t>(r)], rng, isl * R + r);
            }

            syl_detail::SylState best = reps[0];
            for (int r = 1; r < R; ++r) {
                if (reps[static_cast<size_t>(r)].total_score > best.total_score) {
                    best = reps[static_cast<size_t>(r)];
                }
            }

            uint64_t local_evals = 0;
            // Full-sequence evaluation is ~1-2 us, so cap steps sensibly if caller passed 300k
            int use_steps = std::min(job.steps, 40000);
            int trace_stride = (job.trace_points > 0 && isl == 0) ? std::max(1, use_steps / job.trace_points) : use_steps + 1;
            auto deadline = (job.time_budget_ms > 0)
                                ? (t0 + std::chrono::milliseconds(job.time_budget_ms))
                                : std::chrono::steady_clock::time_point::max();

            int warmup_steps = use_steps / 3;
            for (int step = 1; step <= use_steps; ++step) {
                if (job.time_budget_ms > 0 && (step & 255) == 0 &&
                    std::chrono::steady_clock::now() >= deadline) {
                    break;
                }
                bool allow_multi = (step > warmup_steps);
                for (int r = 0; r < R; ++r) {
                    local_evals += syl_detail::step_replica(
                        ctx, reps[static_cast<size_t>(r)], temps[static_cast<size_t>(r)], allow_multi, rng, scratch);
                    if (reps[static_cast<size_t>(r)].total_score > best.total_score) {
                        best = reps[static_cast<size_t>(r)];
                    }
                }
                if (R > 1 && (step % job.swap_interval) == 0) {
                    int parity = (step / job.swap_interval) & 1;
                    for (int r = parity; r + 1 < R; r += 2) {
                        double e1 = reps[static_cast<size_t>(r)].total_score;
                        double e2 = reps[static_cast<size_t>(r + 1)].total_score;
                        double bd = (1.0 / temps[static_cast<size_t>(r)]) - (1.0 / temps[static_cast<size_t>(r + 1)]);
                        double la = bd * (e2 - e1);
                        if (la >= 0.0 || rng.uniform_f64() < std::exp(la)) {
                            std::swap(reps[static_cast<size_t>(r)], reps[static_cast<size_t>(r + 1)]);
                        }
                    }
                }
                if (isl == 0 && (step % trace_stride == 0 || step == use_steps)) {
                    island_outs[0].trace.push_back(TracePoint{
                        step,
                        static_cast<int64_t>(local_evals),
                        best.total_score,
                        best.total_score / std::max(1, ctx.active_tokens),
                    });
                }
            }

            best.recompute_full(ctx);
            if (job.polish) {
                local_evals += syl_detail::greedy_polish(ctx, best, scratch);
                best.recompute_full(ctx);
            }

            island_outs[static_cast<size_t>(isl)].best_state = std::move(best);
            island_outs[static_cast<size_t>(isl)].evals = local_evals;
        }
    };

    std::vector<std::thread> pool;
    pool.reserve(static_cast<size_t>(n_threads));
    for (int t = 0; t < n_threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    std::vector<int> order(static_cast<size_t>(n_islands));
    std::iota(order.begin(), order.end(), 0);
    for (int i = 0; i < n_islands; ++i) res.total_evals += island_outs[static_cast<size_t>(i)].evals;

    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
        return island_outs[static_cast<size_t>(a)].best_state.total_score >
               island_outs[static_cast<size_t>(b)].best_state.total_score;
    });

    const auto& win = island_outs[static_cast<size_t>(order[0])].best_state;
    res.best_score = win.total_score;
    res.best_score_per_char = win.total_score / std::max(1, ctx.active_tokens);
    res.plaintext = model.decode_string(win.expanded.data(), win.expanded_len, true);
    res.key_info = syl_detail::build_syl_key_json(ctx, win);
    res.null_fraction = static_cast<double>(win.null_count) / std::max(1, ctx.active_tokens);
    res.position_residuals = model.residuals(win.expanded.data(), win.expanded_len);
    res.trace = std::move(island_outs[0].trace);

    std::unordered_set<std::string> seen_pt;
    for (int idx : order) {
        const auto& st = island_outs[static_cast<size_t>(idx)].best_state;
        std::string pt = model.decode_string(st.expanded.data(), st.expanded_len, true);
        if (seen_pt.insert(pt).second) {
            CandidateSolution cand;
            cand.score = st.total_score;
            cand.score_per_char = st.total_score / std::max(1, ctx.active_tokens);
            cand.plaintext = std::move(pt);
            cand.key_info = syl_detail::build_syl_key_json(ctx, st);
            cand.null_fraction = static_cast<double>(st.null_count) / std::max(1, ctx.active_tokens);
            res.top_k.push_back(std::move(cand));
            if (static_cast<int>(res.top_k.size()) >= job.top_k) break;
        }
    }

    int n_vote = std::max(1, (n_islands + 1) / 2);
    for (int s = 0; s < ctx.V; ++s) {
        if (ctx.sym_counts[static_cast<size_t>(s)] == 0) continue;
        std::unordered_map<int, int> votes;
        for (int k = 0; k < n_vote; ++k) {
            int cid = island_outs[static_cast<size_t>(order[static_cast<size_t>(k)])]
                          .best_state.sym_to_cand[static_cast<size_t>(s)];
            ++votes[cid];
        }
        int best_cid = 1;
        int best_cnt = -1;
        for (const auto& [cid, cnt] : votes) {
            if (cnt > best_cnt) {
                best_cnt = cnt;
                best_cid = cid;
            }
        }
        SymbolStability ss;
        ss.sym_id = s;
        ss.label = job.vocab_labels[static_cast<size_t>(s)];
        ss.count = ctx.sym_counts[static_cast<size_t>(s)];
        ss.consensus_char = ctx.cands[static_cast<size_t>(best_cid)].label;
        ss.agreement = static_cast<double>(best_cnt) / static_cast<double>(n_vote);
        res.symbol_stability.push_back(std::move(ss));
    }

    auto t1 = std::chrono::steady_clock::now();
    res.elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    res.evals_per_sec = res.elapsed_ms > 0.0 ? (res.total_evals * 1000.0 / res.elapsed_ms) : 0.0;
    return res;
}

} // namespace cf
