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

namespace sub_detail {

struct SubContext {
    const NgramModel& model;
    const CipherJob& job;
    int L = 0;
    int active_tokens = 0;
    int V = 0;
    int A = 26;
    bool is_mono = false;
    bool allow_nulls = false;
    bool has_ocr = false;
    int max_null_tokens = 0;
    double null_cost = -2.60;
    double uni_kl_weight = 0.0;

    // Target language unigram distribution & precomputed log lookup table for O(A) zero-log KL!
    std::array<double, 27> target_p1{};
    std::array<double, 27> log_target_p1{};
    std::vector<double> log_lut; // log_lut[k] = std::log(k + 0.5)

    // Inverted index over primary tokens[i]
    std::vector<int> occ_offset; // size V+1
    std::vector<int> occ_pos;    // flat positions
    std::vector<int> sym_counts; // size V
    std::vector<int> unpinned_syms;
    std::vector<uint8_t> is_pinned; // size V
    std::vector<int> ocr_positions; // positions with >= 1 alt

    SubContext(const NgramModel& m, const CipherJob& j)
        : model(m), job(j), L(static_cast<int>(j.tokens.size())), V(j.vocab_size), A(m.A) {
        is_mono = (j.family == "mono") && (V <= A) && !j.allow_nulls;
        allow_nulls = j.allow_nulls;
        sym_counts.assign(static_cast<size_t>(V), 0);
        for (int32_t t : j.tokens) {
            if (t >= 0 && t < V) {
                ++sym_counts[static_cast<size_t>(t)];
                ++active_tokens;
            }
        }
        occ_offset.assign(static_cast<size_t>(V + 1), 0);
        for (int s = 0; s < V; ++s) {
            occ_offset[static_cast<size_t>(s + 1)] =
                occ_offset[static_cast<size_t>(s)] + sym_counts[static_cast<size_t>(s)];
        }
        occ_pos.resize(static_cast<size_t>(occ_offset[static_cast<size_t>(V)]));
        std::vector<int> cursor = occ_offset;
        for (int i = 0; i < L; ++i) {
            int32_t t = j.tokens[static_cast<size_t>(i)];
            if (t >= 0 && t < V) {
                occ_pos[static_cast<size_t>(cursor[static_cast<size_t>(t)]++)] = i;
            }
        }

        is_pinned.assign(static_cast<size_t>(V), 0);
        for (const auto& [sym, pt] : j.pinned_map) {
            if (sym >= 0 && sym < V && (pt == PT_NULL || (pt >= 0 && pt < A))) {
                is_pinned[static_cast<size_t>(sym)] = 1;
            }
        }
        for (int s = 0; s < V; ++s) {
            if (!is_pinned[static_cast<size_t>(s)] && sym_counts[static_cast<size_t>(s)] > 0) {
                unpinned_syms.push_back(s);
            }
        }

        if (j.ocr_alts.size() == j.tokens.size()) {
            for (int i = 0; i < L; ++i) {
                if (j.tokens[static_cast<size_t>(i)] >= 0 &&
                    !j.ocr_alts[static_cast<size_t>(i)].empty()) {
                    ocr_positions.push_back(i);
                }
            }
        }
        has_ocr = !ocr_positions.empty();

        max_null_tokens = std::max(0, static_cast<int>(std::round(active_tokens * j.max_null_fraction)));
        null_cost = (j.null_cost_override < 0.0f)
                        ? static_cast<double>(j.null_cost_override)
                        : std::min(-2.85, static_cast<double>(m.mean_char_lp) - 0.85);

        // Homophonic unigram Jeffreys divergence regularizer prevents many-to-1 collapse onto {E,S,T,H,R}
        if (j.unigram_kl_weight >= 0.0f) {
            uni_kl_weight = static_cast<double>(j.unigram_kl_weight);
        } else {
            uni_kl_weight = is_mono ? 0.0 : 0.45;
        }

        double sum_p = 0.0;
        for (int a = 0; a < A; ++a) {
            target_p1[static_cast<size_t>(a)] = std::exp(static_cast<double>(m.lp1[static_cast<size_t>(a)]));
            sum_p += target_p1[static_cast<size_t>(a)];
        }
        for (int a = 0; a < A; ++a) {
            target_p1[static_cast<size_t>(a)] /= sum_p;
            log_target_p1[static_cast<size_t>(a)] = std::log(std::max(1e-9, target_p1[static_cast<size_t>(a)]));
        }

        log_lut.resize(static_cast<size_t>(L + 4));
        for (int k = 0; k < L + 4; ++k) {
            log_lut[static_cast<size_t>(k)] = std::log(static_cast<double>(k) + 0.5);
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

    // Fast O(A) zero-std::log Jeffreys divergence penalty against target language unigram distribution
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
            // Symmetric KL: (q - p) * (log q - log p) >= 0
            jeffreys += (q - p) * (log_q - log_p);
        }
        return -uni_kl_weight * static_cast<double>(n_letters) * jeffreys;
    }
};

struct SubState {
    std::vector<int8_t> sym_to_pt;   // size V: 0..A-1 or PT_NULL
    std::vector<int32_t> active_tok; // size L
    std::vector<int8_t> ocr_choice;  // size L: -1 = primary, >=0 index into ocr_alts[pos]
    std::vector<int> overridden_pos; // active OCR override positions
    std::vector<int8_t> compact_pt;  // gap-preserving, NULL-removed plaintext
    std::vector<int> compact_pos;    // size L: index in compact_pt, or -1 if PT_NULL
    std::array<int, 27> pt_counts{}; // count of each plaintext letter 0..A-1
    int non_null_letters = 0;
    int compact_len = 0;
    int null_count = 0;
    double ocr_cost = 0.0;
    double ngram_score = 0.0;
    double uni_score = 0.0;
    double total_score = 0.0;

    // Reusable scratch buffers (zero allocation in hot loop)
    std::vector<uint32_t> stamp;
    uint32_t cur_stamp = 1;
    std::vector<int> dirty_j;
    std::vector<int> affected_cp;
    std::vector<int8_t> scratch_compact;
    std::vector<int> scratch_cpos;

    void init_buffers(const SubContext& ctx) {
        sym_to_pt.assign(static_cast<size_t>(ctx.V), 0);
        active_tok = ctx.job.tokens;
        ocr_choice.assign(static_cast<size_t>(ctx.L), -1);
        overridden_pos.clear();
        compact_pt.resize(static_cast<size_t>(ctx.L));
        compact_pos.assign(static_cast<size_t>(ctx.L), -1);
        pt_counts.fill(0);
        non_null_letters = 0;
        stamp.assign(static_cast<size_t>(ctx.L + 4), 0);
        cur_stamp = 1;
        dirty_j.reserve(256);
        affected_cp.reserve(128);
        scratch_compact.resize(static_cast<size_t>(ctx.L));
        scratch_cpos.resize(static_cast<size_t>(ctx.L));
    }

    // Recompute compact stream, letter counts, & exact score from scratch
    double recompute_full(const SubContext& ctx) {
        compact_len = 0;
        null_count = 0;
        non_null_letters = 0;
        pt_counts.fill(0);
        ocr_cost = 0.0;
        overridden_pos.clear();

        for (int i = 0; i < ctx.L; ++i) {
            int32_t t = ctx.job.tokens[static_cast<size_t>(i)];
            if (ctx.has_ocr && ocr_choice[static_cast<size_t>(i)] >= 0) {
                const auto& alt = ctx.job.ocr_alts[static_cast<size_t>(i)]
                                                  [static_cast<size_t>(ocr_choice[static_cast<size_t>(i)])];
                t = alt.sym;
                ocr_cost += static_cast<double>(ctx.job.ocr_prior_weight) * static_cast<double>(alt.log_prior);
                overridden_pos.push_back(i);
            }
            active_tok[static_cast<size_t>(i)] = t;
            if (t < 0) {
                compact_pos[static_cast<size_t>(i)] = compact_len;
                compact_pt[static_cast<size_t>(compact_len++)] = PT_GAP;
            } else {
                int8_t pt = sym_to_pt[static_cast<size_t>(t)];
                if (pt == PT_NULL) {
                    compact_pos[static_cast<size_t>(i)] = -1;
                    ++null_count;
                } else {
                    compact_pos[static_cast<size_t>(i)] = compact_len;
                    compact_pt[static_cast<size_t>(compact_len++)] = pt;
                    ++pt_counts[static_cast<size_t>(pt)];
                    ++non_null_letters;
                }
            }
        }
        ngram_score = ctx.model.score_full(compact_pt.data(), compact_len);
        uni_score = ctx.unigram_penalty(pt_counts, non_null_letters);
        total_score = ngram_score + uni_score + ctx.null_penalty(null_count) + ocr_cost;
        return total_score;
    }

    inline void bump_stamp() {
        ++cur_stamp;
        if (cur_stamp == 0) {
            std::fill(stamp.begin(), stamp.end(), 0);
            cur_stamp = 1;
        }
    }

    inline void gather_sym_positions(const SubContext& ctx, int sym, std::vector<int>& out_cp) const {
        const int begin = ctx.occ_offset[static_cast<size_t>(sym)];
        const int end = ctx.occ_offset[static_cast<size_t>(sym + 1)];
        if (!ctx.has_ocr) {
            for (int k = begin; k < end; ++k) {
                int p = ctx.occ_pos[static_cast<size_t>(k)];
                int cp = compact_pos[static_cast<size_t>(p)];
                if (cp >= 0) out_cp.push_back(cp);
            }
        } else {
            for (int k = begin; k < end; ++k) {
                int p = ctx.occ_pos[static_cast<size_t>(k)];
                if (active_tok[static_cast<size_t>(p)] == sym) {
                    int cp = compact_pos[static_cast<size_t>(p)];
                    if (cp >= 0) out_cp.push_back(cp);
                }
            }
            for (int p : overridden_pos) {
                if (active_tok[static_cast<size_t>(p)] == sym) {
                    int cp = compact_pos[static_cast<size_t>(p)];
                    if (cp >= 0) out_cp.push_back(cp);
                }
            }
        }
    }

    // Exact O(occ) delta for mutating non-null compact positions (includes exact unigram KL delta!).
    // If commit_if_better_externally == true, leaves BOTH compact_pt AND pt_counts mutated so caller
    // can commit or call rollback_positions().
    inline void eval_delta_positions(
        const SubContext& ctx,
        const std::vector<std::pair<int, int8_t>>& edits,
        bool leave_mutated,
        std::vector<int8_t>& saved_old,
        double& out_d_ng,
        double& out_new_uni) {
        bump_stamp();
        dirty_j.clear();
        const uint32_t st = cur_stamp;
        const int clen = compact_len;
        for (const auto& [cp, _] : edits) {
            int j_end = std::min(clen - 1, cp + 3);
            for (int j = cp; j <= j_end; ++j) {
                if (stamp[static_cast<size_t>(j)] != st) {
                    stamp[static_cast<size_t>(j)] = st;
                    dirty_j.push_back(j);
                }
            }
        }
        double old_part = 0.0;
        const int8_t* ptr = compact_pt.data();
        for (int j : dirty_j) {
            old_part += ctx.model.term_at(ptr, j);
        }

        saved_old.clear();
        saved_old.reserve(edits.size());
        for (const auto& [cp, new_val] : edits) {
            int8_t old_val = compact_pt[static_cast<size_t>(cp)];
            saved_old.push_back(old_val);
            compact_pt[static_cast<size_t>(cp)] = new_val;
            --pt_counts[static_cast<size_t>(old_val)];
            ++pt_counts[static_cast<size_t>(new_val)];
        }

        double new_part = 0.0;
        for (int j : dirty_j) {
            new_part += ctx.model.term_at(ptr, j);
        }
        out_d_ng = new_part - old_part;
        out_new_uni = ctx.unigram_penalty(pt_counts, non_null_letters);

        if (!leave_mutated) {
            for (size_t k = 0; k < edits.size(); ++k) {
                int cp = edits[k].first;
                int8_t cur_v = compact_pt[static_cast<size_t>(cp)];
                int8_t old_v = saved_old[k];
                compact_pt[static_cast<size_t>(cp)] = old_v;
                --pt_counts[static_cast<size_t>(cur_v)];
                ++pt_counts[static_cast<size_t>(old_v)];
            }
        }
    }

    inline void rollback_positions(
        const std::vector<std::pair<int, int8_t>>& edits,
        const std::vector<int8_t>& saved_old) {
        for (size_t k = 0; k < edits.size(); ++k) {
            int cp = edits[k].first;
            int8_t cur_v = compact_pt[static_cast<size_t>(cp)];
            int8_t old_v = saved_old[k];
            compact_pt[static_cast<size_t>(cp)] = old_v;
            --pt_counts[static_cast<size_t>(cur_v)];
            ++pt_counts[static_cast<size_t>(old_v)];
        }
    }

    double eval_null_layout_change(
        const SubContext& ctx,
        int mut_sym,
        int8_t new_pt,
        int mut_ocr_pos,
        int8_t new_ocr_choice,
        int& out_clen,
        int& out_nulls,
        int& out_n_letters,
        std::array<int, 27>& out_counts,
        double& out_ocr_cost,
        double& out_ngram_score,
        double& out_uni_score) {
        out_clen = 0;
        out_nulls = 0;
        out_n_letters = 0;
        out_counts.fill(0);
        out_ocr_cost = 0.0;

        for (int i = 0; i < ctx.L; ++i) {
            int32_t t = ctx.job.tokens[static_cast<size_t>(i)];
            int8_t oc = (i == mut_ocr_pos) ? new_ocr_choice : ocr_choice[static_cast<size_t>(i)];
            if (ctx.has_ocr && oc >= 0) {
                const auto& alt = ctx.job.ocr_alts[static_cast<size_t>(i)][static_cast<size_t>(oc)];
                t = alt.sym;
                out_ocr_cost += static_cast<double>(ctx.job.ocr_prior_weight) * static_cast<double>(alt.log_prior);
            }
            if (t < 0) {
                scratch_cpos[static_cast<size_t>(i)] = out_clen;
                scratch_compact[static_cast<size_t>(out_clen++)] = PT_GAP;
            } else {
                int8_t pt = (t == mut_sym) ? new_pt : sym_to_pt[static_cast<size_t>(t)];
                if (pt == PT_NULL) {
                    scratch_cpos[static_cast<size_t>(i)] = -1;
                    ++out_nulls;
                } else {
                    scratch_cpos[static_cast<size_t>(i)] = out_clen;
                    scratch_compact[static_cast<size_t>(out_clen++)] = pt;
                    ++out_counts[static_cast<size_t>(pt)];
                    ++out_n_letters;
                }
            }
        }
        out_ngram_score = ctx.model.score_full(scratch_compact.data(), out_clen);
        out_uni_score = ctx.unigram_penalty(out_counts, out_n_letters);
        return out_ngram_score + out_uni_score + ctx.null_penalty(out_nulls) + out_ocr_cost;
    }

    void commit_null_layout(
        const SubContext& ctx,
        int mut_sym,
        int8_t new_pt,
        int mut_ocr_pos,
        int8_t new_ocr_choice,
        int new_clen,
        int new_nulls,
        int new_n_letters,
        const std::array<int, 27>& new_counts,
        double new_ocr_cost,
        double new_ngram_score,
        double new_uni_score,
        double new_total) {
        if (mut_sym >= 0) {
            sym_to_pt[static_cast<size_t>(mut_sym)] = new_pt;
        }
        if (mut_ocr_pos >= 0) {
            ocr_choice[static_cast<size_t>(mut_ocr_pos)] = new_ocr_choice;
            int32_t t = ctx.job.tokens[static_cast<size_t>(mut_ocr_pos)];
            if (new_ocr_choice >= 0) {
                t = ctx.job.ocr_alts[static_cast<size_t>(mut_ocr_pos)][static_cast<size_t>(new_ocr_choice)].sym;
            }
            active_tok[static_cast<size_t>(mut_ocr_pos)] = t;
            overridden_pos.clear();
            for (int p : ctx.ocr_positions) {
                if (ocr_choice[static_cast<size_t>(p)] >= 0) overridden_pos.push_back(p);
            }
        }
        compact_pt.swap(scratch_compact);
        compact_pos.swap(scratch_cpos);
        compact_len = new_clen;
        null_count = new_nulls;
        non_null_letters = new_n_letters;
        pt_counts = new_counts;
        ocr_cost = new_ocr_cost;
        ngram_score = new_ngram_score;
        uni_score = new_uni_score;
        total_score = new_total;
    }
};

inline void init_state(const SubContext& ctx, SubState& st, Rng& rng, int island_idx) {
    st.init_buffers(ctx);

    std::vector<uint8_t> pt_used(static_cast<size_t>(ctx.A), 0);
    for (const auto& [sym, pt] : ctx.job.pinned_map) {
        if (sym >= 0 && sym < ctx.V && (pt == PT_NULL || (pt >= 0 && pt < ctx.A))) {
            st.sym_to_pt[static_cast<size_t>(sym)] = static_cast<int8_t>(pt);
            if (pt >= 0 && pt < ctx.A) pt_used[static_cast<size_t>(pt)] = 1;
        }
    }

    std::vector<int> pt_order(static_cast<size_t>(ctx.A));
    std::iota(pt_order.begin(), pt_order.end(), 0);
    std::sort(pt_order.begin(), pt_order.end(), [&](int a, int b) {
        return ctx.model.lp1[static_cast<size_t>(a)] > ctx.model.lp1[static_cast<size_t>(b)];
    });

    if (ctx.is_mono) {
        std::vector<int> avail_pt;
        for (int p : pt_order) {
            if (!pt_used[static_cast<size_t>(p)]) avail_pt.push_back(p);
        }
        std::vector<int> syms = ctx.unpinned_syms;
        std::sort(syms.begin(), syms.end(), [&](int a, int b) {
            return ctx.sym_counts[static_cast<size_t>(a)] > ctx.sym_counts[static_cast<size_t>(b)];
        });
        if (island_idx > 0) {
            for (int i = static_cast<int>(avail_pt.size()) - 1; i > 0; --i) {
                int j = rng.uniform_int(i + 1);
                std::swap(avail_pt[static_cast<size_t>(i)], avail_pt[static_cast<size_t>(j)]);
            }
        }
        for (size_t i = 0; i < syms.size() && i < avail_pt.size(); ++i) {
            st.sym_to_pt[static_cast<size_t>(syms[i])] = static_cast<int8_t>(avail_pt[i]);
        }
    } else {
        std::vector<double> cdf(static_cast<size_t>(ctx.A), 0.0);
        double acc = 0.0;
        for (int a = 0; a < ctx.A; ++a) {
            acc += ctx.target_p1[static_cast<size_t>(a)];
            cdf[static_cast<size_t>(a)] = acc;
        }
        for (int sym : ctx.unpinned_syms) {
            double u = rng.uniform_f64();
            int chosen = ctx.A - 1;
            for (int a = 0; a < ctx.A; ++a) {
                if (u <= cdf[static_cast<size_t>(a)]) {
                    chosen = a;
                    break;
                }
            }
            st.sym_to_pt[static_cast<size_t>(sym)] = static_cast<int8_t>(chosen);
        }
        if (static_cast<int>(ctx.unpinned_syms.size()) >= ctx.A && island_idx % 2 == 0) {
            std::vector<int> syms = ctx.unpinned_syms;
            for (int i = static_cast<int>(syms.size()) - 1; i > 0; --i) {
                int j = rng.uniform_int(i + 1);
                std::swap(syms[static_cast<size_t>(i)], syms[static_cast<size_t>(j)]);
            }
            for (int k = 0; k < std::min(18, ctx.A); ++k) {
                st.sym_to_pt[static_cast<size_t>(syms[static_cast<size_t>(k)])] =
                    static_cast<int8_t>(pt_order[static_cast<size_t>(k)]);
            }
        }
    }

    st.recompute_full(ctx);
}

inline uint64_t step_replica(
    const SubContext& ctx,
    SubState& st,
    double temp,
    Rng& rng,
    std::vector<std::pair<int, int8_t>>& edits_buf,
    std::vector<int8_t>& saved_buf,
    std::vector<int>& pos_buf) {
    const int n_unp = static_cast<int>(ctx.unpinned_syms.size());
    if (n_unp == 0 && !ctx.has_ocr) return 0;

    auto accept = [&](double delta) -> bool {
        if (delta >= 0.0) return true;
        if (temp <= 1e-9) return false;
        return rng.uniform_f64() < std::exp(delta / temp);
    };

    if (ctx.is_mono) {
        int r = rng.uniform_int(100);
        if (r < 75 && n_unp >= 2) {
            int i1 = rng.uniform_int(n_unp);
            int i2 = rng.uniform_int(n_unp - 1);
            if (i2 >= i1) ++i2;
            int s1 = ctx.unpinned_syms[static_cast<size_t>(i1)];
            int s2 = ctx.unpinned_syms[static_cast<size_t>(i2)];
            int8_t p1 = st.sym_to_pt[static_cast<size_t>(s1)];
            int8_t p2 = st.sym_to_pt[static_cast<size_t>(s2)];
            if (p1 == p2) return 0;

            edits_buf.clear();
            pos_buf.clear();
            st.gather_sym_positions(ctx, s1, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, p2);
            pos_buf.clear();
            st.gather_sym_positions(ctx, s2, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, p1);

            double d_ng = 0.0, new_uni = 0.0;
            st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
            double delta = d_ng + (new_uni - st.uni_score);
            if (accept(delta)) {
                st.sym_to_pt[static_cast<size_t>(s1)] = p2;
                st.sym_to_pt[static_cast<size_t>(s2)] = p1;
                st.ngram_score += d_ng;
                st.uni_score = new_uni;
                st.total_score += delta;
            } else {
                st.rollback_positions(edits_buf, saved_buf);
            }
            return 1;
        } else if (r < 92 && n_unp >= 3) {
            int i1 = rng.uniform_int(n_unp);
            int i2 = rng.uniform_int(n_unp - 1);
            if (i2 >= i1) ++i2;
            int i3 = rng.uniform_int(n_unp - 2);
            int a = std::min(i1, i2), b = std::max(i1, i2);
            if (i3 >= a) ++i3;
            if (i3 >= b) ++i3;
            int s1 = ctx.unpinned_syms[static_cast<size_t>(i1)];
            int s2 = ctx.unpinned_syms[static_cast<size_t>(i2)];
            int s3 = ctx.unpinned_syms[static_cast<size_t>(i3)];
            int8_t p1 = st.sym_to_pt[static_cast<size_t>(s1)];
            int8_t p2 = st.sym_to_pt[static_cast<size_t>(s2)];
            int8_t p3 = st.sym_to_pt[static_cast<size_t>(s3)];

            edits_buf.clear();
            pos_buf.clear();
            st.gather_sym_positions(ctx, s1, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, p2);
            pos_buf.clear();
            st.gather_sym_positions(ctx, s2, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, p3);
            pos_buf.clear();
            st.gather_sym_positions(ctx, s3, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, p1);

            double d_ng = 0.0, new_uni = 0.0;
            st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
            double delta = d_ng + (new_uni - st.uni_score);
            if (accept(delta)) {
                st.sym_to_pt[static_cast<size_t>(s1)] = p2;
                st.sym_to_pt[static_cast<size_t>(s2)] = p3;
                st.sym_to_pt[static_cast<size_t>(s3)] = p1;
                st.ngram_score += d_ng;
                st.uni_score = new_uni;
                st.total_score += delta;
            } else {
                st.rollback_positions(edits_buf, saved_buf);
            }
            return 1;
        } else {
            std::vector<uint8_t> used(static_cast<size_t>(ctx.A), 0);
            for (int s = 0; s < ctx.V; ++s) {
                if (ctx.sym_counts[static_cast<size_t>(s)] > 0 || ctx.is_pinned[static_cast<size_t>(s)]) {
                    int8_t p = st.sym_to_pt[static_cast<size_t>(s)];
                    if (p >= 0 && p < ctx.A) used[static_cast<size_t>(p)] = 1;
                }
            }
            std::vector<int8_t> unused;
            for (int p = 0; p < ctx.A; ++p) {
                if (!used[static_cast<size_t>(p)]) unused.push_back(static_cast<int8_t>(p));
            }
            if (unused.empty() || n_unp == 0) return 0;
            int s1 = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
            int8_t np = unused[static_cast<size_t>(rng.uniform_int(static_cast<int>(unused.size())))];
            edits_buf.clear();
            pos_buf.clear();
            st.gather_sym_positions(ctx, s1, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, np);

            double d_ng = 0.0, new_uni = 0.0;
            st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
            double delta = d_ng + (new_uni - st.uni_score);
            if (accept(delta)) {
                st.sym_to_pt[static_cast<size_t>(s1)] = np;
                st.ngram_score += d_ng;
                st.uni_score = new_uni;
                st.total_score += delta;
            } else {
                st.rollback_positions(edits_buf, saved_buf);
            }
            return 1;
        }
    }

    // Homophonic / Nomenclator / OCR mode
    int r = rng.uniform_int(100);

    // 1) OCR position repair move (8% when ocr_alts present)
    if (ctx.has_ocr && r < 8) {
        int pos = ctx.ocr_positions[static_cast<size_t>(rng.uniform_int(static_cast<int>(ctx.ocr_positions.size())))];
        const auto& alts = ctx.job.ocr_alts[static_cast<size_t>(pos)];
        int n_opts = static_cast<int>(alts.size()) + 1;
        int8_t old_ch = st.ocr_choice[static_cast<size_t>(pos)];
        int pick = rng.uniform_int(n_opts - 1);
        int8_t new_ch = static_cast<int8_t>(pick - 1);
        if (new_ch >= old_ch) ++new_ch;

        int32_t old_sym = st.active_tok[static_cast<size_t>(pos)];
        int32_t new_sym = (new_ch < 0) ? ctx.job.tokens[static_cast<size_t>(pos)] : alts[static_cast<size_t>(new_ch)].sym;
        int8_t old_pt = st.sym_to_pt[static_cast<size_t>(old_sym)];
        int8_t new_pt = st.sym_to_pt[static_cast<size_t>(new_sym)];

        double old_lp = (old_ch < 0) ? 0.0 : static_cast<double>(ctx.job.ocr_prior_weight) * alts[static_cast<size_t>(old_ch)].log_prior;
        double new_lp = (new_ch < 0) ? 0.0 : static_cast<double>(ctx.job.ocr_prior_weight) * alts[static_cast<size_t>(new_ch)].log_prior;

        if (old_pt != PT_NULL && new_pt != PT_NULL) {
            int cp = st.compact_pos[static_cast<size_t>(pos)];
            edits_buf.clear();
            edits_buf.emplace_back(cp, new_pt);
            double d_ng = 0.0, new_uni = 0.0;
            st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
            double delta = d_ng + (new_uni - st.uni_score) + (new_lp - old_lp);
            if (accept(delta)) {
                st.ocr_choice[static_cast<size_t>(pos)] = new_ch;
                st.active_tok[static_cast<size_t>(pos)] = new_sym;
                st.overridden_pos.clear();
                for (int p : ctx.ocr_positions) {
                    if (st.ocr_choice[static_cast<size_t>(p)] >= 0) st.overridden_pos.push_back(p);
                }
                st.ocr_cost += (new_lp - old_lp);
                st.ngram_score += d_ng;
                st.uni_score = new_uni;
                st.total_score += delta;
            } else {
                st.rollback_positions(edits_buf, saved_buf);
            }
            return 1;
        } else {
            int new_clen = 0, new_nulls = 0, new_nlet = 0;
            std::array<int, 27> new_cnts{};
            double new_ocr_c = 0.0, new_ng = 0.0, new_uni = 0.0;
            double cand_total = st.eval_null_layout_change(
                ctx, -1, 0, pos, new_ch, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni);
            if (accept(cand_total - st.total_score)) {
                st.commit_null_layout(ctx, -1, 0, pos, new_ch, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni, cand_total);
            }
            return 1;
        }
    }

    if (n_unp == 0) return 0;

    // 2) NULL toggle move (12% when allow_nulls)
    if (ctx.allow_nulls && r < 20) {
        int s = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
        int8_t old_pt = st.sym_to_pt[static_cast<size_t>(s)];
        int8_t new_pt = (old_pt == PT_NULL) ? static_cast<int8_t>(rng.uniform_int(ctx.A)) : PT_NULL;
        int new_clen = 0, new_nulls = 0, new_nlet = 0;
        std::array<int, 27> new_cnts{};
        double new_ocr_c = 0.0, new_ng = 0.0, new_uni = 0.0;
        double cand_total = st.eval_null_layout_change(
            ctx, s, new_pt, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni);
        if (accept(cand_total - st.total_score)) {
            st.commit_null_layout(ctx, s, new_pt, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni, cand_total);
        }
        return 1;
    }

    // 3) Single-symbol reassignment (46%)
    if (r < 66) {
        int s = ctx.unpinned_syms[static_cast<size_t>(rng.uniform_int(n_unp))];
        int8_t old_pt = st.sym_to_pt[static_cast<size_t>(s)];
        int8_t new_pt = static_cast<int8_t>(rng.uniform_int(ctx.A));
        if (new_pt == old_pt) {
            new_pt = static_cast<int8_t>((new_pt + 1 + rng.uniform_int(ctx.A - 1)) % ctx.A);
        }
        if (old_pt == PT_NULL) {
            int new_clen = 0, new_nulls = 0, new_nlet = 0;
            std::array<int, 27> new_cnts{};
            double new_ocr_c = 0.0, new_ng = 0.0, new_uni = 0.0;
            double cand_total = st.eval_null_layout_change(
                ctx, s, new_pt, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni);
            if (accept(cand_total - st.total_score)) {
                st.commit_null_layout(ctx, s, new_pt, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni, cand_total);
            }
            return 1;
        }
        edits_buf.clear();
        pos_buf.clear();
        st.gather_sym_positions(ctx, s, pos_buf);
        for (int cp : pos_buf) edits_buf.emplace_back(cp, new_pt);
        double d_ng = 0.0, new_uni = 0.0;
        st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
        double delta = d_ng + (new_uni - st.uni_score);
        if (accept(delta)) {
            st.sym_to_pt[static_cast<size_t>(s)] = new_pt;
            st.ngram_score += d_ng;
            st.uni_score = new_uni;
            st.total_score += delta;
        } else {
            st.rollback_positions(edits_buf, saved_buf);
        }
        return 1;
    }

    // 4) Two-symbol swap (20%)
    if (r < 86 && n_unp >= 2) {
        int i1 = rng.uniform_int(n_unp);
        int i2 = rng.uniform_int(n_unp - 1);
        if (i2 >= i1) ++i2;
        int s1 = ctx.unpinned_syms[static_cast<size_t>(i1)];
        int s2 = ctx.unpinned_syms[static_cast<size_t>(i2)];
        int8_t p1 = st.sym_to_pt[static_cast<size_t>(s1)];
        int8_t p2 = st.sym_to_pt[static_cast<size_t>(s2)];
        if (p1 == p2) return 0;
        if (p1 == PT_NULL || p2 == PT_NULL) {
            int8_t orig1 = p1, orig2 = p2;
            st.sym_to_pt[static_cast<size_t>(s1)] = orig2;
            st.sym_to_pt[static_cast<size_t>(s2)] = orig1;
            int new_clen = 0, new_nulls = 0, new_nlet = 0;
            std::array<int, 27> new_cnts{};
            double new_ocr_c = 0.0, new_ng = 0.0, new_uni = 0.0;
            double cand_total = st.eval_null_layout_change(
                ctx, -1, 0, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni);
            if (accept(cand_total - st.total_score)) {
                st.commit_null_layout(ctx, -1, 0, -1, -1, new_clen, new_nulls, new_nlet, new_cnts, new_ocr_c, new_ng, new_uni, cand_total);
            } else {
                st.sym_to_pt[static_cast<size_t>(s1)] = orig1;
                st.sym_to_pt[static_cast<size_t>(s2)] = orig2;
            }
            return 1;
        }
        edits_buf.clear();
        pos_buf.clear();
        st.gather_sym_positions(ctx, s1, pos_buf);
        for (int cp : pos_buf) edits_buf.emplace_back(cp, p2);
        pos_buf.clear();
        st.gather_sym_positions(ctx, s2, pos_buf);
        for (int cp : pos_buf) edits_buf.emplace_back(cp, p1);
        double d_ng = 0.0, new_uni = 0.0;
        st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
        double delta = d_ng + (new_uni - st.uni_score);
        if (accept(delta)) {
            st.sym_to_pt[static_cast<size_t>(s1)] = p2;
            st.sym_to_pt[static_cast<size_t>(s2)] = p1;
            st.ngram_score += d_ng;
            st.uni_score = new_uni;
            st.total_score += delta;
        } else {
            st.rollback_positions(edits_buf, saved_buf);
        }
        return 1;
    }

    // 5) Full Letter-Class Swap (14%)
    int8_t la = static_cast<int8_t>(rng.uniform_int(ctx.A));
    int8_t lb = static_cast<int8_t>(rng.uniform_int(ctx.A - 1));
    if (lb >= la) ++lb;
    edits_buf.clear();
    for (int s : ctx.unpinned_syms) {
        int8_t p = st.sym_to_pt[static_cast<size_t>(s)];
        if (p == la || p == lb) {
            int8_t np = (p == la) ? lb : la;
            pos_buf.clear();
            st.gather_sym_positions(ctx, s, pos_buf);
            for (int cp : pos_buf) edits_buf.emplace_back(cp, np);
        }
    }
    if (edits_buf.empty()) return 0;
    double d_ng = 0.0, new_uni = 0.0;
    st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
    double delta = d_ng + (new_uni - st.uni_score);
    if (accept(delta)) {
        for (int s : ctx.unpinned_syms) {
            if (st.sym_to_pt[static_cast<size_t>(s)] == la) st.sym_to_pt[static_cast<size_t>(s)] = lb;
            else if (st.sym_to_pt[static_cast<size_t>(s)] == lb) st.sym_to_pt[static_cast<size_t>(s)] = la;
        }
        st.ngram_score += d_ng;
        st.uni_score = new_uni;
        st.total_score += delta;
    } else {
        st.rollback_positions(edits_buf, saved_buf);
    }
    return 1;
}

inline uint64_t greedy_polish(const SubContext& ctx, SubState& st) {
    uint64_t evals = 0;
    std::vector<std::pair<int, int8_t>> edits_buf;
    std::vector<int8_t> saved_buf;
    std::vector<int> pos_buf;
    const int n_unp = static_cast<int>(ctx.unpinned_syms.size());

    for (int pass = 0; pass < 6; ++pass) {
        bool improved = false;

        if (ctx.is_mono) {
            for (int i = 0; i < n_unp; ++i) {
                for (int j = i + 1; j < n_unp; ++j) {
                    int s1 = ctx.unpinned_syms[static_cast<size_t>(i)];
                    int s2 = ctx.unpinned_syms[static_cast<size_t>(j)];
                    int8_t p1 = st.sym_to_pt[static_cast<size_t>(s1)];
                    int8_t p2 = st.sym_to_pt[static_cast<size_t>(s2)];
                    edits_buf.clear();
                    pos_buf.clear();
                    st.gather_sym_positions(ctx, s1, pos_buf);
                    for (int cp : pos_buf) edits_buf.emplace_back(cp, p2);
                    pos_buf.clear();
                    st.gather_sym_positions(ctx, s2, pos_buf);
                    for (int cp : pos_buf) edits_buf.emplace_back(cp, p1);
                    ++evals;
                    double d_ng = 0.0, new_uni = 0.0;
                    st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
                    double delta = d_ng + (new_uni - st.uni_score);
                    if (delta > 1e-6) {
                        st.sym_to_pt[static_cast<size_t>(s1)] = p2;
                        st.sym_to_pt[static_cast<size_t>(s2)] = p1;
                        st.ngram_score += d_ng;
                        st.uni_score = new_uni;
                        st.total_score += delta;
                        improved = true;
                    } else {
                        st.rollback_positions(edits_buf, saved_buf);
                    }
                }
            }
        } else {
            for (int s : ctx.unpinned_syms) {
                int8_t orig_pt = st.sym_to_pt[static_cast<size_t>(s)];
                double best_total = st.total_score;
                int8_t best_pt = orig_pt;

                if (orig_pt != PT_NULL) {
                    pos_buf.clear();
                    st.gather_sym_positions(ctx, s, pos_buf);
                    for (int cand = 0; cand < ctx.A; ++cand) {
                        if (cand == orig_pt) continue;
                        edits_buf.clear();
                        for (int cp : pos_buf) edits_buf.emplace_back(cp, static_cast<int8_t>(cand));
                        ++evals;
                        double d_ng = 0.0, new_uni = 0.0;
                        st.eval_delta_positions(ctx, edits_buf, false, saved_buf, d_ng, new_uni);
                        double cand_tot = st.total_score + d_ng + (new_uni - st.uni_score);
                        if (cand_tot > best_total + 1e-6) {
                            best_total = cand_tot;
                            best_pt = static_cast<int8_t>(cand);
                        }
                    }
                }
                if (ctx.allow_nulls) {
                    int cl = 0, nn = 0, nl = 0;
                    std::array<int, 27> nc{};
                    double oc = 0.0, ng = 0.0, nu = 0.0;
                    if (orig_pt == PT_NULL) {
                        for (int cand = 0; cand < ctx.A; ++cand) {
                            ++evals;
                            double tot = st.eval_null_layout_change(ctx, s, static_cast<int8_t>(cand), -1, -1, cl, nn, nl, nc, oc, ng, nu);
                            if (tot > best_total + 1e-6) {
                                best_total = tot;
                                best_pt = static_cast<int8_t>(cand);
                            }
                        }
                    } else {
                        ++evals;
                        double tot = st.eval_null_layout_change(ctx, s, PT_NULL, -1, -1, cl, nn, nl, nc, oc, ng, nu);
                        if (tot > best_total + 1e-6) {
                            best_total = tot;
                            best_pt = PT_NULL;
                        }
                    }
                }

                if (best_pt != orig_pt) {
                    st.sym_to_pt[static_cast<size_t>(s)] = best_pt;
                    st.recompute_full(ctx);
                    improved = true;
                }
            }

            // Letter-class pairwise swap polish
            for (int a = 0; a < ctx.A; ++a) {
                for (int b = a + 1; b < ctx.A; ++b) {
                    edits_buf.clear();
                    for (int s : ctx.unpinned_syms) {
                        int8_t p = st.sym_to_pt[static_cast<size_t>(s)];
                        if (p == a || p == b) {
                            int8_t np = static_cast<int8_t>(p == a ? b : a);
                            pos_buf.clear();
                            st.gather_sym_positions(ctx, s, pos_buf);
                            for (int cp : pos_buf) edits_buf.emplace_back(cp, np);
                        }
                    }
                    if (edits_buf.empty()) continue;
                    ++evals;
                    double d_ng = 0.0, new_uni = 0.0;
                    st.eval_delta_positions(ctx, edits_buf, true, saved_buf, d_ng, new_uni);
                    double delta = d_ng + (new_uni - st.uni_score);
                    if (delta > 1e-6) {
                        for (int s : ctx.unpinned_syms) {
                            if (st.sym_to_pt[static_cast<size_t>(s)] == a) st.sym_to_pt[static_cast<size_t>(s)] = static_cast<int8_t>(b);
                            else if (st.sym_to_pt[static_cast<size_t>(s)] == b) st.sym_to_pt[static_cast<size_t>(s)] = static_cast<int8_t>(a);
                        }
                        st.ngram_score += d_ng;
                        st.uni_score = new_uni;
                        st.total_score += delta;
                        improved = true;
                    } else {
                        st.rollback_positions(edits_buf, saved_buf);
                    }
                }
            }

            if (ctx.has_ocr) {
                for (int pos : ctx.ocr_positions) {
                    int8_t orig_ch = st.ocr_choice[static_cast<size_t>(pos)];
                    double best_tot = st.total_score;
                    int8_t best_ch = orig_ch;
                    int n_alts = static_cast<int>(ctx.job.ocr_alts[static_cast<size_t>(pos)].size());
                    for (int ch = -1; ch < n_alts; ++ch) {
                        if (ch == orig_ch) continue;
                        int cl = 0, nn = 0, nl = 0;
                        std::array<int, 27> nc{};
                        double oc = 0.0, ng = 0.0, nu = 0.0;
                        ++evals;
                        double tot = st.eval_null_layout_change(ctx, -1, 0, pos, static_cast<int8_t>(ch), cl, nn, nl, nc, oc, ng, nu);
                        if (tot > best_tot + 1e-6) {
                            best_tot = tot;
                            best_ch = static_cast<int8_t>(ch);
                        }
                    }
                    if (best_ch != orig_ch) {
                        st.ocr_choice[static_cast<size_t>(pos)] = best_ch;
                        st.recompute_full(ctx);
                        improved = true;
                    }
                }
            }
        }
        if (!improved) break;
    }
    return evals;
}

inline json::Value build_sub_key_json(const SubContext& ctx, const SubState& st) {
    auto key_obj = json::Value::make_object();
    auto map_obj = json::Value::make_object();
    auto null_arr = json::Value::make_array();
    for (int s = 0; s < ctx.V; ++s) {
        if (ctx.sym_counts[static_cast<size_t>(s)] == 0 && !ctx.is_pinned[static_cast<size_t>(s)]) continue;
        std::string lbl = ctx.job.vocab_labels[static_cast<size_t>(s)];
        int8_t pt = st.sym_to_pt[static_cast<size_t>(s)];
        if (pt == PT_NULL) {
            map_obj.oval[lbl] = json::Value::make_str("NULL");
            null_arr.aval.push_back(json::Value::make_str(lbl));
        } else {
            map_obj.oval[lbl] = json::Value::make_str(std::string(1, ctx.model.idx_to_char(pt)));
        }
    }
    key_obj.oval["mapping"] = std::move(map_obj);
    key_obj.oval["null_symbols"] = std::move(null_arr);
    return key_obj;
}

} // namespace sub_detail

inline SolveResult solve_substitution(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();
    sub_detail::SubContext ctx(model, job);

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
        sub_detail::SubState best_state;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<IslandOut> island_outs(static_cast<size_t>(n_islands));

    auto temps = make_temp_ladder(job.replicas, job.t_max, job.t_min);
    std::atomic<int> next_island{0};

    auto worker = [&]() {
        std::vector<std::pair<int, int8_t>> edits_buf;
        std::vector<int8_t> saved_buf;
        std::vector<int> pos_buf;
        edits_buf.reserve(256);
        saved_buf.reserve(256);
        pos_buf.reserve(128);

        while (true) {
            int isl = next_island.fetch_add(1);
            if (isl >= n_islands) break;

            Rng rng(job.seed ^ (static_cast<uint64_t>(isl + 1) * 0x9E3779B97F4A7C15ULL));
            int R = job.replicas;
            std::vector<sub_detail::SubState> reps(static_cast<size_t>(R));
            for (int r = 0; r < R; ++r) {
                sub_detail::init_state(ctx, reps[static_cast<size_t>(r)], rng, isl * R + r);
            }

            sub_detail::SubState best = reps[0];
            for (int r = 1; r < R; ++r) {
                if (reps[static_cast<size_t>(r)].total_score > best.total_score) {
                    best = reps[static_cast<size_t>(r)];
                }
            }

            uint64_t local_evals = 0;
            int trace_stride = (job.trace_points > 0 && isl == 0)
                                   ? std::max(1, job.steps / job.trace_points)
                                   : job.steps + 1;
            auto deadline = (job.time_budget_ms > 0)
                                ? (t0 + std::chrono::milliseconds(job.time_budget_ms))
                                : std::chrono::steady_clock::time_point::max();

            for (int step = 1; step <= job.steps; ++step) {
                if (job.time_budget_ms > 0 && (step & 1023) == 0 &&
                    std::chrono::steady_clock::now() >= deadline) {
                    break;
                }
                for (int r = 0; r < R; ++r) {
                    local_evals += sub_detail::step_replica(
                        ctx, reps[static_cast<size_t>(r)], temps[static_cast<size_t>(r)],
                        rng, edits_buf, saved_buf, pos_buf);
                    if (reps[static_cast<size_t>(r)].total_score > best.total_score) {
                        best = reps[static_cast<size_t>(r)];
                    }
                }

                if (R > 1 && (step % job.swap_interval) == 0) {
                    int parity = (step / job.swap_interval) & 1;
                    for (int r = parity; r + 1 < R; r += 2) {
                        double e1 = reps[static_cast<size_t>(r)].total_score;
                        double e2 = reps[static_cast<size_t>(r + 1)].total_score;
                        double beta_diff = (1.0 / temps[static_cast<size_t>(r)]) -
                                           (1.0 / temps[static_cast<size_t>(r + 1)]);
                        double log_acc = beta_diff * (e2 - e1);
                        if (log_acc >= 0.0 || rng.uniform_f64() < std::exp(log_acc)) {
                            std::swap(reps[static_cast<size_t>(r)], reps[static_cast<size_t>(r + 1)]);
                        }
                    }
                }

                if (isl == 0 && (step % trace_stride == 0 || step == job.steps)) {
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
                local_evals += sub_detail::greedy_polish(ctx, best);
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

    const auto& winner = island_outs[static_cast<size_t>(order[0])].best_state;
    res.best_score = winner.total_score;
    res.best_score_per_char = winner.total_score / std::max(1, ctx.active_tokens);
    res.plaintext = model.decode_string(winner.compact_pt.data(), winner.compact_len, true);
    res.key_info = sub_detail::build_sub_key_json(ctx, winner);
    res.null_fraction = static_cast<double>(winner.null_count) / std::max(1, ctx.active_tokens);
    res.position_residuals = model.residuals(winner.compact_pt.data(), winner.compact_len);
    res.trace = std::move(island_outs[0].trace);

    for (int p : winner.overridden_pos) {
        res.ocr_repairs.push_back(OcrRepair{p, job.tokens[static_cast<size_t>(p)], winner.active_tok[static_cast<size_t>(p)]});
    }

    std::unordered_set<std::string> seen_pt;
    for (int idx : order) {
        const auto& st = island_outs[static_cast<size_t>(idx)].best_state;
        std::string pt = model.decode_string(st.compact_pt.data(), st.compact_len, true);
        if (seen_pt.insert(pt).second) {
            CandidateSolution cand;
            cand.score = st.total_score;
            cand.score_per_char = st.total_score / std::max(1, ctx.active_tokens);
            cand.plaintext = std::move(pt);
            cand.key_info = sub_detail::build_sub_key_json(ctx, st);
            cand.null_fraction = static_cast<double>(st.null_count) / std::max(1, ctx.active_tokens);
            cand.ocr_repair_count = static_cast<int>(st.overridden_pos.size());
            res.top_k.push_back(std::move(cand));
            if (static_cast<int>(res.top_k.size()) >= job.top_k) break;
        }
    }

    int n_vote = std::max(1, (n_islands + 1) / 2);
    for (int s = 0; s < ctx.V; ++s) {
        if (ctx.sym_counts[static_cast<size_t>(s)] == 0) continue;
        std::unordered_map<int8_t, int> votes;
        for (int k = 0; k < n_vote; ++k) {
            int8_t pt = island_outs[static_cast<size_t>(order[static_cast<size_t>(k)])]
                            .best_state.sym_to_pt[static_cast<size_t>(s)];
            ++votes[pt];
        }
        int8_t best_pt = 0;
        int best_cnt = -1;
        for (const auto& [pt, cnt] : votes) {
            if (cnt > best_cnt) {
                best_cnt = cnt;
                best_pt = pt;
            }
        }
        SymbolStability ss;
        ss.sym_id = s;
        ss.label = job.vocab_labels[static_cast<size_t>(s)];
        ss.count = ctx.sym_counts[static_cast<size_t>(s)];
        ss.consensus_char = (best_pt == PT_NULL) ? "NULL" : std::string(1, model.idx_to_char(best_pt));
        ss.agreement = static_cast<double>(best_cnt) / static_cast<double>(n_vote);
        res.symbol_stability.push_back(std::move(ss));
    }

    auto t1 = std::chrono::steady_clock::now();
    res.elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    res.evals_per_sec = res.elapsed_ms > 0.0 ? (res.total_evals * 1000.0 / res.elapsed_ms) : 0.0;
    return res;
}

} // namespace cf
