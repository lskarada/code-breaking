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
#include <unordered_set>
#include <vector>

#include "cipher_io.hpp"
#include "ngram.hpp"
#include "rng.hpp"
#include "solver_common.hpp"

namespace cf {

namespace pf_detail {

static constexpr std::array<int, 25> ROW5 = {
    0,  0,  0,  0,  0,
    5,  5,  5,  5,  5,
    10, 10, 10, 10, 10,
    15, 15, 15, 15, 15,
    20, 20, 20, 20, 20,
};
static constexpr std::array<int, 25> COL5 = {
    0, 1, 2, 3, 4,
    0, 1, 2, 3, 4,
    0, 1, 2, 3, 4,
    0, 1, 2, 3, 4,
    0, 1, 2, 3, 4,
};
static constexpr std::array<int, 5> PREV5 = {4, 0, 1, 2, 3};
static constexpr std::array<int, 25> PREV_ROW5 = {
    20, 20, 20, 20, 20,
    0,  0,  0,  0,  0,
    5,  5,  5,  5,  5,
    10, 10, 10, 10, 10,
    15, 15, 15, 15, 15,
};

struct Grid5 {
    std::array<int8_t, 25> sq{};
    std::array<uint8_t, 25> pos{}; // letter -> cell index 0..24

    void rebuild_pos() {
        for (int i = 0; i < 25; ++i) {
            pos[static_cast<size_t>(sq[static_cast<size_t>(i)])] = static_cast<uint8_t>(i);
        }
    }

    void init_random(Rng& rng) {
        for (int i = 0; i < 25; ++i) sq[static_cast<size_t>(i)] = static_cast<int8_t>(i);
        for (int i = 24; i > 0; --i) {
            int j = rng.uniform_int(i + 1);
            std::swap(sq[static_cast<size_t>(i)], sq[static_cast<size_t>(j)]);
        }
        rebuild_pos();
    }

    void swap_cells(int a, int b) {
        int8_t la = sq[static_cast<size_t>(a)];
        int8_t lb = sq[static_cast<size_t>(b)];
        sq[static_cast<size_t>(a)] = lb;
        sq[static_cast<size_t>(b)] = la;
        pos[static_cast<size_t>(la)] = static_cast<uint8_t>(b);
        pos[static_cast<size_t>(lb)] = static_cast<uint8_t>(a);
    }

    void swap_letters(int la, int lb) {
        int pa = pos[static_cast<size_t>(la)];
        int pb = pos[static_cast<size_t>(lb)];
        swap_cells(pa, pb);
    }

    void swap_rows(int r1, int r2) {
        for (int c = 0; c < 5; ++c) swap_cells(r1 * 5 + c, r2 * 5 + c);
    }

    void swap_cols(int c1, int c2) {
        for (int r = 0; r < 5; ++r) swap_cells(r * 5 + c1, r * 5 + c2);
    }

    Grid5 permuted_rows(const std::array<int, 5>& perm) const {
        Grid5 out;
        for (int r = 0; r < 5; ++r) {
            int src = perm[static_cast<size_t>(r)];
            for (int c = 0; c < 5; ++c) {
                int8_t ch = sq[static_cast<size_t>(src * 5 + c)];
                out.sq[static_cast<size_t>(r * 5 + c)] = ch;
                out.pos[static_cast<size_t>(ch)] = static_cast<uint8_t>(r * 5 + c);
            }
        }
        return out;
    }

    Grid5 permuted_cols(const std::array<int, 5>& perm) const {
        Grid5 out;
        for (int r = 0; r < 5; ++r) {
            for (int c = 0; c < 5; ++c) {
                int src = perm[static_cast<size_t>(c)];
                int8_t ch = sq[static_cast<size_t>(r * 5 + src)];
                out.sq[static_cast<size_t>(r * 5 + c)] = ch;
                out.pos[static_cast<size_t>(ch)] = static_cast<uint8_t>(r * 5 + c);
            }
        }
        return out;
    }

    void flip_h() {
        for (int r = 0; r < 5; ++r) {
            swap_cells(r * 5 + 0, r * 5 + 4);
            swap_cells(r * 5 + 1, r * 5 + 3);
        }
    }

    void flip_v() {
        for (int c = 0; c < 5; ++c) {
            swap_cells(0 * 5 + c, 4 * 5 + c);
            swap_cells(1 * 5 + c, 3 * 5 + c);
        }
    }

    void transpose() {
        for (int r = 0; r < 5; ++r) {
            for (int c = r + 1; c < 5; ++c) {
                swap_cells(r * 5 + c, c * 5 + r);
            }
        }
    }

    void shift_row(int r, int shift) {
        std::array<int8_t, 5> tmp{};
        for (int c = 0; c < 5; ++c) tmp[static_cast<size_t>((c + shift) % 5)] = sq[static_cast<size_t>(r * 5 + c)];
        for (int c = 0; c < 5; ++c) {
            int8_t ch = tmp[static_cast<size_t>(c)];
            sq[static_cast<size_t>(r * 5 + c)] = ch;
            pos[static_cast<size_t>(ch)] = static_cast<uint8_t>(r * 5 + c);
        }
    }

    void shift_col(int c, int shift) {
        std::array<int8_t, 5> tmp{};
        for (int r = 0; r < 5; ++r) tmp[static_cast<size_t>((r + shift) % 5)] = sq[static_cast<size_t>(r * 5 + c)];
        for (int r = 0; r < 5; ++r) {
            int8_t ch = tmp[static_cast<size_t>(r)];
            sq[static_cast<size_t>(r * 5 + c)] = ch;
            pos[static_cast<size_t>(ch)] = static_cast<uint8_t>(r * 5 + c);
        }
    }

    std::string to_string(const NgramModel& model) const {
        std::string s;
        s.reserve(25);
        for (int i = 0; i < 25; ++i) s.push_back(model.idx_to_char(sq[static_cast<size_t>(i)]));
        return s;
    }
};

// Standard Playfair encrypt & decrypt (25-letter alphabet, J merged into I)
inline void encrypt_playfair(const std::vector<int8_t>& pt, const Grid5& g, std::vector<int8_t>& ct) {
    int L = static_cast<int>(pt.size()) & ~1;
    ct.resize(static_cast<size_t>(L));
    for (int i = 0; i < L; i += 2) {
        int p1 = g.pos[static_cast<size_t>(pt[static_cast<size_t>(i)])];
        int p2 = g.pos[static_cast<size_t>(pt[static_cast<size_t>(i + 1)])];
        int r1 = p1 / 5, c1 = p1 % 5;
        int r2 = p2 / 5, c2 = p2 % 5;
        if (r1 == r2) {
            ct[static_cast<size_t>(i)] = g.sq[static_cast<size_t>(r1 * 5 + (c1 + 1) % 5)];
            ct[static_cast<size_t>(i + 1)] = g.sq[static_cast<size_t>(r2 * 5 + (c2 + 1) % 5)];
        } else if (c1 == c2) {
            ct[static_cast<size_t>(i)] = g.sq[static_cast<size_t>(((r1 + 1) % 5) * 5 + c1)];
            ct[static_cast<size_t>(i + 1)] = g.sq[static_cast<size_t>(((r2 + 1) % 5) * 5 + c2)];
        } else {
            ct[static_cast<size_t>(i)] = g.sq[static_cast<size_t>(r1 * 5 + c2)];
            ct[static_cast<size_t>(i + 1)] = g.sq[static_cast<size_t>(r2 * 5 + c1)];
        }
    }
}

inline void decrypt_playfair(const std::vector<int8_t>& ct, const Grid5& g, std::vector<int8_t>& pt) {
    const int L = static_cast<int>(ct.size()) & ~1;
    pt.resize(static_cast<size_t>(L));
    const int8_t* ct_p = ct.data();
    int8_t* pt_p = pt.data();
    const int8_t* sq = g.sq.data();
    const uint8_t* pos = g.pos.data();
    for (int i = 0; i < L; i += 2) {
        int p1 = pos[static_cast<size_t>(ct_p[i])];
        int p2 = pos[static_cast<size_t>(ct_p[i + 1])];
        int r1 = ROW5[static_cast<size_t>(p1)], c1 = COL5[static_cast<size_t>(p1)];
        int r2 = ROW5[static_cast<size_t>(p2)], c2 = COL5[static_cast<size_t>(p2)];
        if (r1 == r2) {
            pt_p[i] = sq[static_cast<size_t>(r1 + PREV5[static_cast<size_t>(c1)])];
            pt_p[i + 1] = sq[static_cast<size_t>(r2 + PREV5[static_cast<size_t>(c2)])];
        } else if (c1 == c2) {
            pt_p[i] = sq[static_cast<size_t>(PREV_ROW5[static_cast<size_t>(p1)] + c1)];
            pt_p[i + 1] = sq[static_cast<size_t>(PREV_ROW5[static_cast<size_t>(p2)] + c2)];
        } else {
            pt_p[i] = sq[static_cast<size_t>(r1 + c2)];
            pt_p[i + 1] = sq[static_cast<size_t>(r2 + c1)];
        }
    }
}

// WWII German Doppelkasten (Horizontal Two-Square) encrypt & decrypt (exact bijection over 625 digraphs):
// Encrypt: p1 in L -> (r1, c1), p2 in R -> (r2, c2).
//   if r1 != r2: ct1 = R[r1, c2], ct2 = L[r2, c1]
//   if r1 == r2: ct1 = R[r1, (c1 + 1) % 5], ct2 = L[r1, (c2 + 1) % 5]
// Decrypt: ct1 in R -> (r1, c_a), ct2 in L -> (r2, c_b).
//   if r1 != r2: p1 = L[r1, c_b], p2 = R[r2, c_a]
//   if r1 == r2: p1 = L[r1, (c_a + 4) % 5], p2 = R[r1, (c_b + 4) % 5]
inline void encrypt_doppelkasten(const std::vector<int8_t>& pt, const Grid5& L, const Grid5& R, std::vector<int8_t>& ct) {
    int n = static_cast<int>(pt.size()) & ~1;
    ct.resize(static_cast<size_t>(n));
    for (int i = 0; i < n; i += 2) {
        int p1 = L.pos[static_cast<size_t>(pt[static_cast<size_t>(i)])];
        int p2 = R.pos[static_cast<size_t>(pt[static_cast<size_t>(i + 1)])];
        int r1 = p1 / 5, c1 = p1 % 5;
        int r2 = p2 / 5, c2 = p2 % 5;
        if (r1 != r2) {
            ct[static_cast<size_t>(i)] = R.sq[static_cast<size_t>(r1 * 5 + c2)];
            ct[static_cast<size_t>(i + 1)] = L.sq[static_cast<size_t>(r2 * 5 + c1)];
        } else {
            ct[static_cast<size_t>(i)] = R.sq[static_cast<size_t>(r1 * 5 + (c1 + 1) % 5)];
            ct[static_cast<size_t>(i + 1)] = L.sq[static_cast<size_t>(r1 * 5 + (c2 + 1) % 5)];
        }
    }
}

inline void decrypt_doppelkasten(const std::vector<int8_t>& ct, const Grid5& L, const Grid5& R, std::vector<int8_t>& pt) {
    const int n = static_cast<int>(ct.size()) & ~1;
    pt.resize(static_cast<size_t>(n));
    const int8_t* ct_p = ct.data();
    int8_t* pt_p = pt.data();
    const int8_t* lsq = L.sq.data();
    const int8_t* rsq = R.sq.data();
    const uint8_t* lpos = L.pos.data();
    const uint8_t* rpos = R.pos.data();
    for (int i = 0; i < n; i += 2) {
        int q1 = rpos[static_cast<size_t>(ct_p[i])];
        int q2 = lpos[static_cast<size_t>(ct_p[i + 1])];
        int r1 = ROW5[static_cast<size_t>(q1)], ca = COL5[static_cast<size_t>(q1)];
        int r2 = ROW5[static_cast<size_t>(q2)], cb = COL5[static_cast<size_t>(q2)];
        if (r1 != r2) {
            pt_p[i] = lsq[static_cast<size_t>(r1 + cb)];
            pt_p[i + 1] = rsq[static_cast<size_t>(r2 + ca)];
        } else {
            pt_p[i] = lsq[static_cast<size_t>(r1 + PREV5[static_cast<size_t>(ca)])];
            pt_p[i + 1] = rsq[static_cast<size_t>(r1 + PREV5[static_cast<size_t>(cb)])];
        }
    }
}

inline void mutate_grid(Grid5& g, Rng& rng) {
    int r = rng.uniform_int(100);
    if (r < 72) {
        int a = rng.uniform_int(25);
        int b = rng.uniform_int(24);
        if (b >= a) ++b;
        g.swap_cells(a, b);
    } else if (r < 84) {
        int a = rng.uniform_int(5);
        int b = rng.uniform_int(4);
        if (b >= a) ++b;
        g.swap_rows(a, b);
    } else if (r < 94) {
        int a = rng.uniform_int(5);
        int b = rng.uniform_int(4);
        if (b >= a) ++b;
        g.swap_cols(a, b);
    } else if (r < 97) {
        g.flip_h();
    } else if (r < 99) {
        g.flip_v();
    } else {
        g.transpose();
    }
}

// Symmetry-aware Doppelkasten move operator (avoids exact identity moves like twin same-row swap).
inline void mutate_doppelkasten(Grid5& c1, Grid5& c2, Rng& rng) {
    int pick = rng.uniform_int(100);
    if (pick < 35) {
        int a = rng.uniform_int(25), b = rng.uniform_int(24);
        if (b >= a) ++b;
        c1.swap_cells(a, b);
    } else if (pick < 70) {
        int a = rng.uniform_int(25), b = rng.uniform_int(24);
        if (b >= a) ++b;
        c2.swap_cells(a, b);
    } else if (pick < 76) {
        // Coupled twin-cell swap: simultaneous swap in L and R to cross saddle points
        int a1 = rng.uniform_int(25), b1 = rng.uniform_int(24);
        if (b1 >= a1) ++b1;
        int a2 = rng.uniform_int(25), b2 = rng.uniform_int(24);
        if (b2 >= a2) ++b2;
        c1.swap_cells(a1, b1);
        c2.swap_cells(a2, b2);
    } else if (pick < 80) {
        // Coupled letter-identity swap across both L and R
        int la = rng.uniform_int(25), lb = rng.uniform_int(24);
        if (lb >= la) ++lb;
        c1.swap_letters(la, lb);
        c2.swap_letters(la, lb);
    } else if (pick < 87) {
        // Single-grid row swap (realigns L rows against R rows; never twin-row swap which is identity)
        int a = rng.uniform_int(5), b = rng.uniform_int(4);
        if (b >= a) ++b;
        if (rng.uniform_int(2) == 0) c1.swap_rows(a, b);
        else c2.swap_rows(a, b);
    } else if (pick < 93) {
        // Single-grid col swap (preserves 80% r1!=r2 digraphs while optimizing 20% r1==r2 alignment)
        int a = rng.uniform_int(5), b = rng.uniform_int(4);
        if (b >= a) ++b;
        if (rng.uniform_int(2) == 0) c1.swap_cols(a, b);
        else c2.swap_cols(a, b);
    } else if (pick < 97) {
        // Single-grid row or col cyclic rotation
        int rc = rng.uniform_int(5);
        int sh = 1 + rng.uniform_int(4);
        int sub = rng.uniform_int(4);
        if (sub == 0) c1.shift_row(rc, sh);
        else if (sub == 1) c2.shift_row(rc, sh);
        else if (sub == 2) c1.shift_col(rc, sh);
        else c2.shift_col(rc, sh);
    } else if (pick < 99) {
        // Coupled column swap across L & R (breaks cyclic column ordering on r1==r2)
        int a = rng.uniform_int(5), b = rng.uniform_int(4);
        if (b >= a) ++b;
        c1.swap_cols(a, b);
        c2.swap_cols(a, b);
    } else {
        // Single-grid flip
        int sub = rng.uniform_int(4);
        if (sub == 0) c1.flip_h();
        else if (sub == 1) c2.flip_h();
        else if (sub == 2) c1.flip_v();
        else c2.flip_v();
    }
}

} // namespace pf_detail

inline SolveResult solve_playfair(const NgramModel& model, const CipherJob& job) {
    auto t0 = std::chrono::steady_clock::now();
    bool is_dk = (job.family == "doppelkasten");

    SolveResult res;
    res.family = job.family;
    res.lang = model.lang;
    res.expected_char_lp = model.mean_char_lp;
    res.seed = job.seed;

    // Normalize tokens into 25-letter space (J merged into I if 26-letter input)
    std::vector<int8_t> ct;
    ct.reserve(job.tokens.size());
    for (int32_t t : job.tokens) {
        if (t < 0) continue;
        int v = t;
        if (model.A == 26) {
            // Map 26-letter index into 25-letter (J=9 -> I=8, K..Z shift -1)
            v = v % 26;
            if (v == 9) v = 8;
            else if (v > 9) --v;
        } else {
            v = v % 25;
        }
        ct.push_back(static_cast<int8_t>(v));
    }
    int L = static_cast<int>(ct.size()) & ~1;
    ct.resize(static_cast<size_t>(L));
    if (L < 2) {
        res.best_score = 0.0;
        res.best_score_per_char = 0.0;
        res.key_info = json::Value::make_object();
        return res;
    }

    // Helper: score 25-letter plaintext using either exact raw lp4 or a custom quadgram table (e.g., Jelinek-Mercer mix4)
    auto score_pt25_with = [&](const std::vector<int8_t>& pt25, std::vector<int8_t>& tmp26, const float* p4_tab) -> double {
        const int8_t* ptr = pt25.data();
        if (model.A != 25) {
            tmp26.resize(static_cast<size_t>(L));
            for (int i = 0; i < L; ++i) {
                int8_t v = pt25[static_cast<size_t>(i)];
                tmp26[static_cast<size_t>(i)] = static_cast<int8_t>(v >= 9 ? v + 1 : v);
            }
            ptr = tmp26.data();
        }
        if (p4_tab == model.lp4.data()) {
            return model.score_contiguous(ptr, L);
        }
        const float* p1 = model.lp1.data();
        const float* p2 = model.lp2.data();
        const float* p3 = model.lp3.data();
        const int a = model.A;
        const int a2 = model.A2;
        double total = p1[ptr[0]];
        if (L == 1) return total;
        int c0 = ptr[0], c1 = ptr[1];
        total += p2[c0 * a + c1];
        if (L == 2) return total;
        int c2 = ptr[2];
        int ctx = (c0 * a + c1) * a + c2;
        total += p3[ctx];
        for (int i = 3; i < L; ++i) {
            int c = ptr[i];
            total += p4_tab[ctx * a + c];
            ctx = (ctx - (ctx / a2) * a2) * a + c;
        }
        return total;
    };

    // For Doppelkasten on large sharp corpora, raw conditional lp4 has deep (-18 nat) unseen cliffs that
    // trap isolated correct digraphs. Build a single-lookup Jelinek-Mercer probability-space mixture table:
    //   mix4(d|a,b,c) = log(0.35*P4(d|a,b,c) + 0.30*P3(d|b,c) + 0.25*P2(d|c) + 0.10*P1(d))
    // This creates a smooth multi-scale funnel from unigram -> bigram -> trigram -> quadgram with zero runtime cost.
    std::vector<float> dk_mix4;
    double dk_tm = 10.0;
    if (is_dk) {
        const int a = model.A;
        const int a2 = model.A2;
        const int a3 = model.A3;
        dk_mix4.resize(model.lp4.size());
        std::vector<double> p1(static_cast<size_t>(a));
        std::vector<double> p2(static_cast<size_t>(a2));
        std::vector<double> p3(static_cast<size_t>(a3));
        for (int i = 0; i < a; ++i) p1[static_cast<size_t>(i)] = std::exp(static_cast<double>(model.lp1[static_cast<size_t>(i)]));
        for (int i = 0; i < a2; ++i) p2[static_cast<size_t>(i)] = std::exp(static_cast<double>(model.lp2[static_cast<size_t>(i)]));
        for (int i = 0; i < a3; ++i) p3[static_cast<size_t>(i)] = std::exp(static_cast<double>(model.lp3[static_cast<size_t>(i)]));
        for (int c0 = 0; c0 < a; ++c0) {
            for (int c1 = 0; c1 < a; ++c1) {
                for (int c2 = 0; c2 < a; ++c2) {
                    const int bc = c1 * a + c2;
                    const int abc = (c0 * a + c1) * a + c2;
                    for (int c3 = 0; c3 < a; ++c3) {
                        const size_t idx = static_cast<size_t>(abc * a + c3);
                        const double p4 = std::exp(static_cast<double>(model.lp4[idx]));
                        const double mix = 0.35 * p4 + 0.30 * p3[static_cast<size_t>(bc * a + c3)] +
                                           0.25 * p2[static_cast<size_t>(c2 * a + c3)] +
                                           0.10 * p1[static_cast<size_t>(c3)];
                        dk_mix4[idx] = static_cast<float>(std::log(std::max(1e-12, mix)));
                    }
                }
            }
        }
        // Estimate free-energy melting temperature T_m = Delta_E / ln(25!^2) directly from random-key baseline!
        Rng est_rng(job.seed ^ 0xA5A5A5A5A5A5A5A5ULL);
        std::vector<int8_t> est_pt(static_cast<size_t>(L));
        std::vector<int8_t> est_tmp(static_cast<size_t>(L));
        double rand_sum = 0.0;
        const int n_est = 8;
        for (int k = 0; k < n_est; ++k) {
            pf_detail::Grid5 rg1, rg2;
            rg1.init_random(est_rng);
            rg2.init_random(est_rng);
            pf_detail::decrypt_doppelkasten(ct, rg1, rg2, est_pt);
            rand_sum += score_pt25_with(est_pt, est_tmp, dk_mix4.data());
        }
        double rand_spc = (rand_sum / n_est) / L;
        // Expected mix4 log-prob of true plaintext is slightly below mean_char_lp due to mixture dilution (~ -0.32)
        double est_true_spc = static_cast<double>(model.mean_char_lp) - 0.32;
        double delta_e = std::max(120.0, static_cast<double>(L) * std::max(0.8, est_true_spc - rand_spc));
        // ln(25!^2) = 116.017
        dk_tm = std::clamp(delta_e / 116.0, 2.5, 45.0);
    }

    int n_threads = resolve_threads(job.threads);
    int n_islands = job.islands > 0 ? job.islands : n_threads;
    n_threads = std::min(n_threads, n_islands);
    res.threads_used = n_threads;
    res.islands_used = n_islands;

    struct IslandOut {
        pf_detail::Grid5 g1, g2;
        std::vector<int8_t> pt25;
        double score = -1e18;
        uint64_t evals = 0;
        std::vector<TracePoint> trace;
    };
    std::vector<IslandOut> outs(static_cast<size_t>(n_islands));

    double eff_tmax = std::max(job.t_max, 12.0);
    auto temps_pf = make_temp_ladder(job.replicas, eff_tmax, job.t_min);

    // Pack Doppelkasten Parallel Tempering replicas tightly across the crystallization transition [0.46*Tm .. 1.12*Tm]
    // plus one cold quenching replica at 0.16*Tm!
    std::vector<double> temps_dk(static_cast<size_t>(job.replicas), 0.25);
    if (is_dk) {
        int R = job.replicas;
        if (R == 1) {
            temps_dk[0] = 0.55 * dk_tm;
        } else if (R == 2) {
            temps_dk[0] = 1.05 * dk_tm;
            temps_dk[1] = 0.45 * dk_tm;
        } else {
            for (int r = 0; r < R - 1; ++r) {
                double f = static_cast<double>(r) / static_cast<double>(R - 2);
                temps_dk[static_cast<size_t>(r)] = dk_tm * (1.12 - 0.66 * f);
            }
            temps_dk[static_cast<size_t>(R - 1)] = std::max(0.25, 0.16 * dk_tm);
        }
    }
    std::atomic<int> next_isl{0};

    auto worker = [&]() {
        std::vector<int8_t> pt_buf(static_cast<size_t>(L));
        std::vector<int8_t> tmp26(static_cast<size_t>(L));

        auto eval_grids_tab = [&](const pf_detail::Grid5& g1, const pf_detail::Grid5& g2, const float* p4_tab) -> double {
            if (!is_dk) pf_detail::decrypt_playfair(ct, g1, pt_buf);
            else pf_detail::decrypt_doppelkasten(ct, g1, g2, pt_buf);
            return score_pt25_with(pt_buf, tmp26, p4_tab);
        };

        auto polish_dk_rows = [&](pf_detail::Grid5& g1, pf_detail::Grid5& g2, double& best_sc, const float* p4_tab, uint64_t& evals) -> bool {
            std::array<int, 5> perm = {0, 1, 2, 3, 4};
            pf_detail::Grid5 best_g2 = g2;
            bool imp = false;
            do {
                pf_detail::Grid5 cand = g2.permuted_rows(perm);
                ++evals;
                double sc = eval_grids_tab(g1, cand, p4_tab);
                if (sc > best_sc + 1e-6) {
                    best_sc = sc;
                    best_g2 = cand;
                    imp = true;
                }
            } while (std::next_permutation(perm.begin(), perm.end()));
            if (imp) g2 = best_g2;
            return imp;
        };

        auto polish_dk_cols_fast = [&](pf_detail::Grid5& g1, pf_detail::Grid5& g2, double& best_sc, const float* p4_tab, uint64_t& evals) -> bool {
            bool any_imp = false;
            std::array<int, 5> perm = {0, 1, 2, 3, 4};
            pf_detail::Grid5 best_g1 = g1;
            bool imp1 = false;
            do {
                pf_detail::Grid5 cand = g1.permuted_cols(perm);
                ++evals;
                double sc = eval_grids_tab(cand, g2, p4_tab);
                if (sc > best_sc + 1e-6) {
                    best_sc = sc;
                    best_g1 = cand;
                    imp1 = true;
                }
            } while (std::next_permutation(perm.begin(), perm.end()));
            if (imp1) {
                g1 = best_g1;
                any_imp = true;
            }
            perm = {0, 1, 2, 3, 4};
            pf_detail::Grid5 best_g2 = g2;
            bool imp2 = false;
            do {
                pf_detail::Grid5 cand = g2.permuted_cols(perm);
                ++evals;
                double sc = eval_grids_tab(g1, cand, p4_tab);
                if (sc > best_sc + 1e-6) {
                    best_sc = sc;
                    best_g2 = cand;
                    imp2 = true;
                }
            } while (std::next_permutation(perm.begin(), perm.end()));
            if (imp2) {
                g2 = best_g2;
                any_imp = true;
            }
            return any_imp;
        };

        // Globally optimal joint column alignment over all 4! * 5! = 2880 non-equivalent pairs
        // (fixing permL[0] = 0 mods out the exact simultaneous cyclic column-shift symmetry).
        auto polish_dk_cols_exact = [&](pf_detail::Grid5& g1, pf_detail::Grid5& g2, double& best_sc, const float* p4_tab, uint64_t& evals) -> bool {
            std::array<int, 5> permL = {0, 1, 2, 3, 4};
            pf_detail::Grid5 best_g1 = g1;
            pf_detail::Grid5 best_g2 = g2;
            bool imp = false;
            do {
                pf_detail::Grid5 c1 = g1.permuted_cols(permL);
                std::array<int, 5> permR = {0, 1, 2, 3, 4};
                do {
                    pf_detail::Grid5 c2 = g2.permuted_cols(permR);
                    ++evals;
                    double sc = eval_grids_tab(c1, c2, p4_tab);
                    if (sc > best_sc + 1e-6) {
                        best_sc = sc;
                        best_g1 = c1;
                        best_g2 = c2;
                        imp = true;
                    }
                } while (std::next_permutation(permR.begin(), permR.end()));
            } while (std::next_permutation(permL.begin() + 1, permL.end()));
            if (imp) {
                g1 = best_g1;
                g2 = best_g2;
            }
            return imp;
        };

        auto polish_2opt_cells = [&](pf_detail::Grid5& g1, pf_detail::Grid5& g2, double& best_sc, const float* p4_tab, uint64_t& evals, int max_passes) -> bool {
            bool any_imp = false;
            for (int pass = 0; pass < max_passes; ++pass) {
                bool imp = false;
                for (int a = 0; a < 25; ++a) {
                    for (int b = a + 1; b < 25; ++b) {
                        g1.swap_cells(a, b);
                        ++evals;
                        double sc = eval_grids_tab(g1, g2, p4_tab);
                        if (sc > best_sc + 1e-6) {
                            best_sc = sc;
                            imp = true;
                            any_imp = true;
                        } else {
                            g1.swap_cells(a, b);
                        }
                    }
                }
                if (is_dk) {
                    for (int a = 0; a < 25; ++a) {
                        for (int b = a + 1; b < 25; ++b) {
                            g2.swap_cells(a, b);
                            ++evals;
                            double sc = eval_grids_tab(g1, g2, p4_tab);
                            if (sc > best_sc + 1e-6) {
                                best_sc = sc;
                                imp = true;
                                any_imp = true;
                            } else {
                                g2.swap_cells(a, b);
                            }
                        }
                    }
                }
                if (!imp) break;
            }
            return any_imp;
        };

        while (true) {
            int isl = next_isl.fetch_add(1);
            if (isl >= n_islands) break;
            Rng rng(job.seed ^ (static_cast<uint64_t>(isl + 1) * 0xD1B54A32D192ED03ULL));

            struct Rep {
                pf_detail::Grid5 g1, g2;
                double score = -1e18;
            };
            int R = job.replicas;
            std::vector<Rep> reps(static_cast<size_t>(R));
            uint64_t evals = 0;
            int trace_stride = (job.trace_points > 0 && isl == 0) ? std::max(1, job.steps / job.trace_points) : job.steps + 1;
            auto deadline = (job.time_budget_ms > 0)
                                ? (t0 + std::chrono::milliseconds(job.time_budget_ms))
                                : std::chrono::steady_clock::time_point::max();

            if (!is_dk) {
                // Standard 5x5 Playfair Parallel Tempering
                const float* raw4 = model.lp4.data();
                for (int r = 0; r < R; ++r) {
                    reps[static_cast<size_t>(r)].g1.init_random(rng);
                    reps[static_cast<size_t>(r)].score = eval_grids_tab(reps[static_cast<size_t>(r)].g1, reps[static_cast<size_t>(r)].g2, raw4);
                    ++evals;
                }
                Rep best = reps[0];
                for (int r = 1; r < R; ++r) {
                    if (reps[static_cast<size_t>(r)].score > best.score) best = reps[static_cast<size_t>(r)];
                }

                for (int step = 1; step <= job.steps; ++step) {
                    if (job.time_budget_ms > 0 && (step & 1023) == 0 &&
                        std::chrono::steady_clock::now() >= deadline) {
                        break;
                    }
                    for (int r = 0; r < R; ++r) {
                        auto& rep = reps[static_cast<size_t>(r)];
                        pf_detail::Grid5 c1 = rep.g1;
                        pf_detail::mutate_grid(c1, rng);
                        ++evals;
                        double sc = eval_grids_tab(c1, rep.g2, raw4);
                        double delta = sc - rep.score;
                        double T = temps_pf[static_cast<size_t>(r)];
                        if (delta >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(delta / T))) {
                            rep.g1 = c1;
                            rep.score = sc;
                            if (sc > best.score) best = rep;
                        }
                    }
                    if (R > 1 && (step % job.swap_interval) == 0) {
                        int par = (step / job.swap_interval) & 1;
                        for (int r = par; r + 1 < R; r += 2) {
                            double e1 = reps[static_cast<size_t>(r)].score;
                            double e2 = reps[static_cast<size_t>(r + 1)].score;
                            double bd = (1.0 / temps_pf[static_cast<size_t>(r)]) - (1.0 / temps_pf[static_cast<size_t>(r + 1)]);
                            double la = bd * (e2 - e1);
                            if (la >= 0.0 || rng.uniform_f64() < std::exp(la)) {
                                std::swap(reps[static_cast<size_t>(r)], reps[static_cast<size_t>(r + 1)]);
                            }
                        }
                    }
                    if (isl == 0 && (step % trace_stride == 0 || step == job.steps)) {
                        outs[0].trace.push_back(TracePoint{step, static_cast<int64_t>(evals), best.score, best.score / L});
                    }
                }

                if (job.polish) {
                    polish_2opt_cells(best.g1, best.g2, best.score, raw4, evals, 3);
                }

                eval_grids_tab(best.g1, best.g2, raw4);
                outs[static_cast<size_t>(isl)].g1 = best.g1;
                outs[static_cast<size_t>(isl)].g2 = best.g2;
                outs[static_cast<size_t>(isl)].pt25 = pt_buf;
                outs[static_cast<size_t>(isl)].score = best.score;
                outs[static_cast<size_t>(isl)].evals = evals;
            } else {
                // WWII Doppelkasten: Multi-scale Jelinek-Mercer (mix4) Crystallization-Window PT
                // (with per-island T_m jitter so islands bracket the exact glass transition on any text/lang)
                // followed by exact raw-lp4 row/column symmetry alignment and 2-opt polish.
                const float* mix4 = dk_mix4.data();
                const float* raw4 = model.lp4.data();
                const bool use_pt = (R > 1);
                const int dk_swap_iv = std::min(job.swap_interval, 50);
                const int s_cryst = std::max(1, (job.steps * 80) / 100);
                const double isl_mult = 0.86 + 0.28 * static_cast<double>(isl % 6) / 5.0;
                std::vector<double> isl_temps(static_cast<size_t>(R));
                for (int r = 0; r < R; ++r) isl_temps[static_cast<size_t>(r)] = temps_dk[static_cast<size_t>(r)] * isl_mult;

                for (int r = 0; r < R; ++r) {
                    reps[static_cast<size_t>(r)].g1.init_random(rng);
                    reps[static_cast<size_t>(r)].g2.init_random(rng);
                    reps[static_cast<size_t>(r)].score = eval_grids_tab(reps[static_cast<size_t>(r)].g1, reps[static_cast<size_t>(r)].g2, mix4);
                    ++evals;
                }
                Rep best_mix = reps[0];
                for (int r = 1; r < R; ++r) {
                    if (reps[static_cast<size_t>(r)].score > best_mix.score) best_mix = reps[static_cast<size_t>(r)];
                }

                for (int step = 1; step <= job.steps; ++step) {
                    if (job.time_budget_ms > 0 && (step & 1023) == 0 &&
                        std::chrono::steady_clock::now() >= deadline) {
                        break;
                    }
                    // Midpoint symmetry-alignment kick on coldest replica to escape row/col permutation traps
                    if (job.steps >= 20000 && step == job.steps / 2) {
                        auto& cold = reps[static_cast<size_t>(R - 1)];
                        if (polish_dk_rows(cold.g1, cold.g2, cold.score, mix4, evals) ||
                            polish_dk_cols_fast(cold.g1, cold.g2, cold.score, mix4, evals)) {
                            if (cold.score > best_mix.score) best_mix = cold;
                        }
                    }
                    for (int r = 0; r < R; ++r) {
                        auto& rep = reps[static_cast<size_t>(r)];
                        pf_detail::Grid5 c1 = rep.g1;
                        pf_detail::Grid5 c2 = rep.g2;
                        pf_detail::mutate_doppelkasten(c1, c2, rng);
                        ++evals;
                        double sc = eval_grids_tab(c1, c2, mix4);
                        double delta = sc - rep.score;

                        double T = 1.0;
                        if (use_pt) {
                            T = isl_temps[static_cast<size_t>(r)];
                        } else {
                            // Single-replica fallback: Crystallization-window SA
                            double t_hi = 1.05 * dk_tm * isl_mult;
                            double t_mid = 0.48 * dk_tm * isl_mult;
                            double t_lo = std::max(0.25, 0.04 * dk_tm);
                            if (step <= s_cryst) {
                                double f = static_cast<double>(step - 1) / static_cast<double>(s_cryst);
                                T = t_hi + (t_mid - t_hi) * f;
                            } else {
                                double f = static_cast<double>(step - s_cryst) / static_cast<double>(std::max(1, job.steps - s_cryst));
                                T = t_mid * std::pow(t_lo / t_mid, f);
                            }
                        }

                        if (delta >= 0.0 || (T > 1e-9 && rng.uniform_f64() < std::exp(delta / T))) {
                            rep.g1 = c1;
                            rep.g2 = c2;
                            rep.score = sc;
                            if (sc > best_mix.score) best_mix = rep;
                        }
                    }

                    if (use_pt && (step % dk_swap_iv) == 0) {
                        int par = (step / dk_swap_iv) & 1;
                        for (int r = par; r + 1 < R; r += 2) {
                            double e1 = reps[static_cast<size_t>(r)].score;
                            double e2 = reps[static_cast<size_t>(r + 1)].score;
                            double bd = (1.0 / isl_temps[static_cast<size_t>(r)]) - (1.0 / isl_temps[static_cast<size_t>(r + 1)]);
                            double la = bd * (e2 - e1);
                            if (la >= 0.0 || rng.uniform_f64() < std::exp(la)) {
                                std::swap(reps[static_cast<size_t>(r)], reps[static_cast<size_t>(r + 1)]);
                            }
                        }
                    }

                    if (isl == 0 && (step % trace_stride == 0 || step == job.steps)) {
                        double sc4 = eval_grids_tab(best_mix.g1, best_mix.g2, raw4);
                        ++evals;
                        outs[0].trace.push_back(TracePoint{step, static_cast<int64_t>(evals), sc4, sc4 / L});
                    }
                }

                // Evaluate best_mix and coldest replica under exact raw lp4 and pick the higher one to polish
                Rep best4;
                best4.g1 = best_mix.g1;
                best4.g2 = best_mix.g2;
                best4.score = eval_grids_tab(best4.g1, best4.g2, raw4);
                ++evals;
                for (int r = 0; r < R; ++r) {
                    double sc4 = eval_grids_tab(reps[static_cast<size_t>(r)].g1, reps[static_cast<size_t>(r)].g2, raw4);
                    ++evals;
                    if (sc4 > best4.score) {
                        best4.g1 = reps[static_cast<size_t>(r)].g1;
                        best4.g2 = reps[static_cast<size_t>(r)].g2;
                        best4.score = sc4;
                    }
                }

                // Exact structural polish under raw lp4: row-alignment + col-alignment + 2-opt cell swaps
                if (job.polish) {
                    for (int round = 0; round < 3; ++round) {
                        bool imp = false;
                        if (polish_dk_rows(best4.g1, best4.g2, best4.score, raw4, evals)) imp = true;
                        if (polish_dk_cols_fast(best4.g1, best4.g2, best4.score, raw4, evals)) imp = true;
                        if (polish_2opt_cells(best4.g1, best4.g2, best4.score, raw4, evals, 2)) imp = true;
                        if (!imp) break;
                    }
                    if (L <= 4000 && job.steps >= 5000) {
                        if (polish_dk_cols_exact(best4.g1, best4.g2, best4.score, raw4, evals)) {
                            polish_2opt_cells(best4.g1, best4.g2, best4.score, raw4, evals, 2);
                        }
                    }
                }

                eval_grids_tab(best4.g1, best4.g2, raw4);
                outs[static_cast<size_t>(isl)].g1 = best4.g1;
                outs[static_cast<size_t>(isl)].g2 = best4.g2;
                outs[static_cast<size_t>(isl)].pt25 = pt_buf;
                outs[static_cast<size_t>(isl)].score = best4.score;
                outs[static_cast<size_t>(isl)].evals = evals;
            }
        }
    };

    std::vector<std::thread> pool;
    for (int t = 0; t < n_threads; ++t) pool.emplace_back(worker);
    for (auto& th : pool) th.join();

    std::vector<int> order(static_cast<size_t>(n_islands));
    std::iota(order.begin(), order.end(), 0);
    for (const auto& o : outs) res.total_evals += o.evals;
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
        return outs[static_cast<size_t>(a)].score > outs[static_cast<size_t>(b)].score;
    });

    auto decode25 = [&](const std::vector<int8_t>& p25) -> std::string {
        std::string s;
        s.reserve(p25.size());
        for (int8_t v : p25) {
            int c = v >= 9 ? v + 1 : v;
            s.push_back(static_cast<char>('A' + c));
        }
        return s;
    };

    auto grid25_str = [&](const pf_detail::Grid5& g) -> std::string {
        std::string s;
        s.reserve(25);
        for (int i = 0; i < 25; ++i) {
            int c = g.sq[static_cast<size_t>(i)] >= 9 ? g.sq[static_cast<size_t>(i)] + 1 : g.sq[static_cast<size_t>(i)];
            s.push_back(static_cast<char>('A' + c));
        }
        return s;
    };

    auto make_key_json = [&](const IslandOut& o) {
        auto ko = json::Value::make_object();
        ko.oval["grid_1"] = json::Value::make_str(grid25_str(o.g1));
        if (is_dk) ko.oval["grid_2"] = json::Value::make_str(grid25_str(o.g2));
        return ko;
    };

    const auto& win = outs[static_cast<size_t>(order[0])];
    res.best_score = win.score;
    res.best_score_per_char = win.score / L;
    res.plaintext = decode25(win.pt25);
    res.key_info = make_key_json(win);
    if (model.A == 25) {
        res.position_residuals = model.residuals(win.pt25.data(), L);
    } else {
        std::vector<int8_t> t26(static_cast<size_t>(L));
        for (int i = 0; i < L; ++i) t26[static_cast<size_t>(i)] = static_cast<int8_t>(win.pt25[static_cast<size_t>(i)] >= 9 ? win.pt25[static_cast<size_t>(i)] + 1 : win.pt25[static_cast<size_t>(i)]);
        res.position_residuals = model.residuals(t26.data(), L);
    }
    res.trace = std::move(outs[0].trace);

    std::unordered_set<std::string> seen;
    for (int idx : order) {
        const auto& o = outs[static_cast<size_t>(idx)];
        std::string pt = decode25(o.pt25);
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
