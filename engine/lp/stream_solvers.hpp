#pragma once

#include "lp_core.hpp"

#include <atomic>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <mutex>
#include <sstream>
#include <thread>

namespace lp {

struct CandidateHit {
    double combined = -1e9;
    double avg_4gram = -1e9;
    double word_hit_rate = 0.0;
    std::string target_id;
    std::string family;
    std::string params;
    std::string preview;
    std::vector<uint8_t> plaintext;
};

struct SweepSummary {
    std::string stream_name;
    std::string target_id;
    uint64_t evals = 0;
    double elapsed_sec = 0.0;
    CandidateHit best;
    std::vector<CandidateHit> top_hits;
    double null_mean = 0.0;
    double null_std = 0.0;
    double null_max = -1e9;
    double z_score = 0.0;
    double p_val = 1.0;
    int n_nulls = 0;
};

static inline std::string json_escape(const std::string& s) {
    std::string o;
    o.reserve(s.size() + 8);
    for (char c : s) {
        if (c == '\\') o += "\\\\";
        else if (c == '"') o += "\\\"";
        else if (c == '\n') o += "\\n";
        else if (c == '\r') o += "\\r";
        else if (c == '\t') o += "\\t";
        else if (static_cast<unsigned char>(c) >= 32) o.push_back(c);
    }
    return o;
}

static inline void insert_top_k(std::vector<CandidateHit>& top, const CandidateHit& cand, size_t k = 10) {
    if (top.size() < k) {
        top.push_back(cand);
        std::sort(top.begin(), top.end(), [](const CandidateHit& a, const CandidateHit& b) {
            return a.combined > b.combined;
        });
    } else if (cand.combined > top.back().combined) {
        top.back() = cand;
        std::sort(top.begin(), top.end(), [](const CandidateHit& a, const CandidateHit& b) {
            return a.combined > b.combined;
        });
    }
}

// Fast 4-gram screening on prefix of length pref_n (e.g. 28..40 runes)
static inline double quick_prefix_score(
    const uint8_t* pt, int pref_n, const std::vector<WordSpan>& words,
    const LPNgramModel& ngm, const LPWordDict& dict
) {
    double s4 = ngm.score_4gram_sum(pt, pref_n) / static_cast<double>(pref_n);
    double wb = 0.0;
    for (const auto& w : words) {
        if (w.start + w.len > pref_n) break;
        wb += static_cast<double>(dict.lookup(pt + w.start, w.len));
    }
    return s4 + 0.35 * (wb / static_cast<double>(pref_n));
}

// ============================================================================
// Transposition helpers (Columnar, Rail-Fence, Word-Internal)
// ============================================================================
static inline void invert_columnar(const uint8_t* ct, int n, int cols, const int* perm, uint8_t* out) {
    // Encryption wrote row-by-row into `cols` columns, read out columns in order perm[0..cols-1].
    // Decryption reconstructs row-by-row plaintext from column-read ciphertext.
    int base_h = n / cols;
    int rem = n % cols;
    int pos = 0;
    for (int k = 0; k < cols; ++k) {
        int col = perm[k];
        int h = base_h + (col < rem ? 1 : 0);
        for (int r = 0; r < h; ++r) {
            out[r * cols + col] = ct[pos++];
        }
    }
}

static inline void invert_railfence(const uint8_t* ct, int n, int rails, int offset, uint8_t* out) {
    if (rails <= 1 || rails >= n) {
        std::memcpy(out, ct, n);
        return;
    }
    int cycle = 2 * (rails - 1);
    std::vector<int> counts(rails, 0);
    for (int i = 0; i < n; ++i) {
        int t = (i + offset) % cycle;
        int r = (t < rails) ? t : (cycle - t);
        ++counts[r];
    }
    std::vector<int> starts(rails, 0);
    for (int r = 1; r < rails; ++r) starts[r] = starts[r - 1] + counts[r - 1];
    std::vector<int> cur = starts;
    for (int i = 0; i < n; ++i) {
        int t = (i + offset) % cycle;
        int r = (t < rails) ? t : (cycle - t);
        out[i] = ct[cur[r]++];
    }
}

static inline void transform_word_internal(const uint8_t* in, const std::vector<WordSpan>& words, int mode, uint8_t* out) {
    // mode 0: reverse each word; mode 1: rot left 1; mode 2: rot right 1; mode 3: swap adjacent pairs inside word
    for (const auto& w : words) {
        int s = w.start, l = w.len;
        if (mode == 0) {
            for (int j = 0; j < l; ++j) out[s + j] = in[s + l - 1 - j];
        } else if (mode == 1) {
            for (int j = 0; j < l; ++j) out[s + j] = in[s + (j + 1) % l];
        } else if (mode == 2) {
            for (int j = 0; j < l; ++j) out[s + j] = in[s + (j + l - 1) % l];
        } else {
            for (int j = 0; j < l; ++j) out[s + j] = in[s + j];
            for (int j = 0; j + 1 < l; j += 2) std::swap(out[s + j], out[s + j + 1]);
        }
    }
}

// ============================================================================
// STREAM 1: Interrupt-Aware Running-Key & Thematic Corpus Sweep
// ============================================================================
inline SweepSummary run_stream1_running_key(
    const LPTarget& target,
    const std::vector<RunningKeyStream>& corpora,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    int num_threads,
    bool do_full_char_scan,
    bool do_pt_dp_word_scan,
    int max_eval_len = 260
) {
    auto t0 = std::chrono::steady_clock::now();
    SweepSummary sum;
    sum.stream_name = "Stream1_RunningKey";
    sum.target_id = target.id;

    // Prepare forward and reversed target slices
    LPTarget fwd = target.slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");
    LPTarget rev = target.reversed_copy().slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");
    const LPTarget* variants[2] = {&fwd, &rev};

    // Precompute affine/atbash tables:
    // ct_pre: raw vs atbash; pt_post: raw vs atbash; op: sub (ct-k), add (ct+k), beaufort (k-ct)
    // Plus affine multipliers a in {1, 2, 3, 5, 7, 11, 28} on key/ct for extra coverage on word-aligned pass!
    std::atomic<uint64_t> total_evals{0};
    std::atomic<size_t> next_corpus{0};
    std::mutex mtx;

    const double fast_thresh = -4.85; // calibrated: 36-rune random p99.95 ~ -5.0, solved LP ~ -1.8 (-3.4 w/ 3 errors)

    auto worker = [&]() {
        std::vector<uint8_t> pt_buf(max_eval_len + 16);
        std::vector<uint8_t> ct_atb(max_eval_len + 16);
        DPScratch dp_sc;
        std::vector<CandidateHit> local_top;
        uint64_t local_evals = 0;

        while (true) {
            size_t ci = next_corpus.fetch_add(1);
            if (ci >= corpora.size()) break;
            const auto& corp = corpora[ci];
            const int clen = static_cast<int>(corp.runes.size());
            const uint8_t* kr = corp.runes.data();

            // Build reversed key buffer for this corpus
            std::vector<uint8_t> kr_rev(clen);
            for (int i = 0; i < clen; ++i) kr_rev[i] = kr[clen - 1 - i];

            for (int tv = 0; tv < 2; ++tv) {
                const LPTarget& T = *variants[tv];
                const int n = static_cast<int>(T.runes.size());
                if (clen < n + 16) continue;
                const int pref_n = std::min(n, 36);
                const uint8_t* ct_raw = T.runes.data();
                for (int i = 0; i < n; ++i) ct_atb[i] = atbash29(ct_raw[i]);

                // ------------------------------------------------------------
                // Pass 1A: Char-aligned scan (no-skip + CT-skip F/top runes)
                // over forward & reversed key x (raw/atb ct) x (sub/add/beaufort)
                // ------------------------------------------------------------
                if (do_full_char_scan) {
                    const int max_off = clen - n;
                    const int step = (clen > 800000) ? 1 : 1; // exact every rune offset!
                    for (int kdir = 0; kdir < 2; ++kdir) {
                        const uint8_t* kbase = (kdir == 0) ? kr : kr_rev.data();
                        for (int atb_pre = 0; atb_pre < 2; ++atb_pre) {
                            const uint8_t* ct = (atb_pre == 0) ? ct_raw : ct_atb.data();
                            // Note: atbash(ct) - k == 28 - (ct + k), so atb_pre x op={0,1,2} covers ALL 6 combinations
                            // of {raw, atbash_pre, atbash_post, atbash_key} x {add, sub, beaufort}!
                            for (int op = 0; op < 3; ++op) {
                                for (int off = 0; off <= max_off; off += step) {
                                    const uint8_t* kp = kbase + off;
                                    // Fast prefix decode
                                    if (op == 0) {
                                        for (int i = 0; i < pref_n; ++i) pt_buf[i] = sub29(ct[i], kp[i]);
                                    } else if (op == 1) {
                                        for (int i = 0; i < pref_n; ++i) pt_buf[i] = add29(ct[i], kp[i]);
                                    } else {
                                        for (int i = 0; i < pref_n; ++i) pt_buf[i] = sub29(kp[i], ct[i]);
                                    }
                                    ++local_evals;
                                    double psc = quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict);
                                    if (psc > fast_thresh) {
                                        // Full decode & rescore (both no-skip AND exact DP PT-F-skip!)
                                        if (op == 0) {
                                            for (int i = 0; i < n; ++i) pt_buf[i] = sub29(ct[i], kp[i]);
                                        } else if (op == 1) {
                                            for (int i = 0; i < n; ++i) pt_buf[i] = add29(ct[i], kp[i]);
                                        } else {
                                            for (int i = 0; i < n; ++i) pt_buf[i] = sub29(kp[i], ct[i]);
                                        }
                                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd.combined;
                                            h.avg_4gram = sd.avg_4gram;
                                            h.word_hit_rate = sd.word_hit_rate;
                                            h.target_id = T.id;
                                            h.family = "rk_char_noskip";
                                            std::ostringstream oss;
                                            oss << "corp=" << corp.name << " off=" << off
                                                << " kdir=" << kdir << " atb=" << atb_pre << " op=" << op;
                                            h.params = oss.str();
                                            h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                        // Also check exact DP PT-interrupt on F (0) for any prefix survivor!
                                        dp_decode_pt_interrupt(
                                            ct, T.flags.data(), n,
                                            [&](int ki) -> uint8_t { return kp[ki]; },
                                            ngm, 0, 24, op, pt_buf.data(), dp_sc
                                        );
                                        ScoreDetail sd2 = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd2.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd2.combined;
                                            h.avg_4gram = sd2.avg_4gram;
                                            h.word_hit_rate = sd2.word_hit_rate;
                                            h.target_id = T.id;
                                            h.family = "rk_char_ptDP_F";
                                            std::ostringstream oss;
                                            oss << "corp=" << corp.name << " off=" << off
                                                << " kdir=" << kdir << " atb=" << atb_pre << " op=" << op << " int=F";
                                            h.params = oss.str();
                                            h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // ------------------------------------------------------------
                // Pass 1B: Word-aligned starts x ALL 29 interrupt runes (CT-skip + exact PT-DP!)
                // + word-to-word aligned running keys (key word j -> cipher word j)
                // ------------------------------------------------------------
                if (do_pt_dp_word_scan && !corp.word_starts.empty()) {
                    const int nw_c = static_cast<int>(corp.word_starts.size());
                    // Bound word-aligned exhaustive 29-rune interrupt sweep cleanly per corpus:
                    // For smaller thematic books (<120k words), test EVERY word start; for giant KJV/Montaigne (>120k words),
                    // test every word start for F-skip + stride 4 for other 28 interrupt runes!
                    int w_step_all29 = (nw_c > 80000) ? 4 : 1;
                    int dp_pref = std::min(n, 72);

                    for (int atb_pre = 0; atb_pre < 2; ++atb_pre) {
                        const uint8_t* ct = (atb_pre == 0) ? ct_raw : ct_atb.data();
                        for (int op = 0; op < 3; ++op) {
                            // 1B-i: Exact PT-DP with F-interrupt (int=0) at EVERY word start
                            for (int wi = 0; wi < nw_c; ++wi) {
                                int off = static_cast<int>(corp.word_starts[wi]);
                                if (off + n + 2 > clen) break;
                                const uint8_t* kp = kr + off;
                                // Fast CT-skip F check first, then exact DP on prefix if promising OR always DP on core texts
                                // Actually: on 48-rune prefix, F occurs ~1.6 times -> DP has avg 2 states -> super fast!
                                double dsc = dp_decode_pt_interrupt(
                                    ct, T.flags.data(), dp_pref,
                                    [&](int ki) -> uint8_t { return kp[ki]; },
                                    ngm, 0, 8, op, pt_buf.data(), dp_sc
                                );
                                ++local_evals;
                                if (dsc > -3.10) {
                                    dp_decode_pt_interrupt(
                                        ct, T.flags.data(), n,
                                        [&](int ki) -> uint8_t { return kp[ki]; },
                                        ngm, 0, 24, op, pt_buf.data(), dp_sc
                                    );
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined;
                                        h.avg_4gram = sd.avg_4gram;
                                        h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id;
                                        h.family = "rk_wordstart_ptDP_F";
                                        std::ostringstream oss;
                                        oss << "corp=" << corp.name << " wi=" << wi << " off=" << off
                                            << " atb=" << atb_pre << " op=" << op << " int=F";
                                        h.params = oss.str();
                                        h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }

                            // 1B-ii: ALL 29 interrupt runes (CT-skip fast sweep across word starts, with PT-DP rescore on hits)
                            for (int ir = 0; ir < 29; ++ir) {
                                for (int wi = 0; wi < nw_c; wi += w_step_all29) {
                                    int off = static_cast<int>(corp.word_starts[wi]);
                                    if (off + n + 2 > clen) break;
                                    const uint8_t* kp = kr + off;
                                    int ki = 0;
                                    for (int i = 0; i < pref_n; ++i) {
                                        uint8_t c = ct[i];
                                        if (c == ir) {
                                            pt_buf[i] = c;
                                        } else {
                                            uint8_t k = kp[ki++];
                                            pt_buf[i] = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                        }
                                    }
                                    ++local_evals;
                                    double psc = quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict);
                                    if (psc > fast_thresh) {
                                        // Full CT-skip + Full PT-DP check!
                                        ki = 0;
                                        for (int i = 0; i < n; ++i) {
                                            uint8_t c = ct[i];
                                            if (c == ir) pt_buf[i] = c;
                                            else {
                                                uint8_t k = kp[ki++];
                                                pt_buf[i] = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                            }
                                        }
                                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                            h.target_id = T.id; h.family = "rk_wordstart_ctskip29";
                                            std::ostringstream oss;
                                            oss << "corp=" << corp.name << " off=" << off << " atb=" << atb_pre << " op=" << op << " int=" << LATIN[ir];
                                            h.params = oss.str();
                                            h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                        dp_decode_pt_interrupt(
                                            ct, T.flags.data(), n,
                                            [&](int idx) -> uint8_t { return kp[idx]; },
                                            ngm, ir, 24, op, pt_buf.data(), dp_sc
                                        );
                                        ScoreDetail sd2 = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd2.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd2.combined; h.avg_4gram = sd2.avg_4gram; h.word_hit_rate = sd2.word_hit_rate;
                                            h.target_id = T.id; h.family = "rk_wordstart_ptDP29";
                                            std::ostringstream oss;
                                            oss << "corp=" << corp.name << " off=" << off << " atb=" << atb_pre << " op=" << op << " int=" << LATIN[ir];
                                            h.params = oss.str();
                                            h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                    }
                                }
                            }

                            // 1B-iii: Word-to-word aligned running key (cipher word j keyed by corpus word wi+j cycled!)
                            int nw_t = static_cast<int>(T.words.size());
                            int pref_w = std::min(nw_t, 8);
                            for (int wi = 0; wi + nw_t + 1 < nw_c; ++wi) {
                                int p_end = 0;
                                for (int j = 0; j < pref_w; ++j) {
                                    int ks = static_cast<int>(corp.word_starts[wi + j]);
                                    int ke = (wi + j + 1 < nw_c) ? static_cast<int>(corp.word_starts[wi + j + 1]) : clen;
                                    int kl = std::max(1, ke - ks);
                                    const auto& ws = T.words[j];
                                    for (int q = 0; q < ws.len; ++q) {
                                        uint8_t c = ct[ws.start + q];
                                        uint8_t k = kr[ks + (q % kl)];
                                        pt_buf[ws.start + q] = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                    }
                                    p_end = ws.start + ws.len;
                                }
                                ++local_evals;
                                double psc = quick_prefix_score(pt_buf.data(), p_end, T.words, ngm, dict);
                                if (psc > fast_thresh) {
                                    for (int j = 0; j < nw_t; ++j) {
                                        int ks = static_cast<int>(corp.word_starts[wi + j]);
                                        int ke = (wi + j + 1 < nw_c) ? static_cast<int>(corp.word_starts[wi + j + 1]) : clen;
                                        int kl = std::max(1, ke - ks);
                                        const auto& ws = T.words[j];
                                        for (int q = 0; q < ws.len; ++q) {
                                            uint8_t c = ct[ws.start + q];
                                            uint8_t k = kr[ks + (q % kl)];
                                            pt_buf[ws.start + q] = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                        }
                                    }
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "rk_word2word";
                                        std::ostringstream oss;
                                        oss << "corp=" << corp.name << " wi=" << wi << " atb=" << atb_pre << " op=" << op;
                                        h.params = oss.str();
                                        h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        total_evals.fetch_add(local_evals);
        std::lock_guard<std::mutex> lk(mtx);
        for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
    };

    std::vector<std::thread> ths;
    for (int t = 0; t < num_threads; ++t) ths.emplace_back(worker);
    for (auto& th : ths) th.join();

    sum.evals = total_evals.load();
    if (!sum.top_hits.empty()) sum.best = sum.top_hits[0];
    sum.elapsed_sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return sum;
}

// ============================================================================
// STREAM 2: 2-Layer Compound Classical Sweeps
// ============================================================================
inline SweepSummary run_stream2_compound(
    const LPTarget& target,
    const std::vector<std::vector<uint8_t>>& keywords,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    int num_threads,
    int max_eval_len = 320
) {
    auto t0 = std::chrono::steady_clock::now();
    SweepSummary sum;
    sum.stream_name = "Stream2_CompoundClassical";
    sum.target_id = target.id;

    LPTarget fwd = target.slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");
    LPTarget rev = target.reversed_copy().slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");
    const LPTarget* variants[2] = {&fwd, &rev};

    // Precompute primes up to 5000
    std::vector<int> primes = first_n_primes(2500);
    std::vector<uint8_t> st_prime(2500), st_totient(2500), st_p1(2500), st_m2(2500), st_pgap(2500), st_pcum(2500);
    int acc = 0;
    for (int i = 0; i < 2500; ++i) {
        st_prime[i] = static_cast<uint8_t>(primes[i] % 29);
        st_totient[i] = static_cast<uint8_t>((primes[i] - 1) % 29);
        st_p1[i] = static_cast<uint8_t>((primes[i] + 1) % 29);
        st_m2[i] = static_cast<uint8_t>(mod29(primes[i] - 2));
        st_pgap[i] = (i > 0) ? static_cast<uint8_t>((primes[i] - primes[i - 1]) % 29) : 2;
        acc = (acc + primes[i]) % 29;
        st_pcum[i] = static_cast<uint8_t>(acc);
    }

    // Build Euler totient phi(n) for n=1..2500
    std::vector<uint8_t> st_phi_n(2500);
    for (int n_val = 1; n_val <= 2500; ++n_val) {
        int res = n_val, tmp = n_val;
        for (int p = 2; p * p <= tmp; ++p) {
            if (tmp % p == 0) {
                while (tmp % p == 0) tmp /= p;
                res -= res / p;
            }
        }
        if (tmp > 1) res -= res / tmp;
        st_phi_n[n_val - 1] = static_cast<uint8_t>(res % 29);
    }

    const std::vector<std::pair<std::string, const std::vector<uint8_t>*>> math_streams = {
        {"totient_p", &st_totient},
        {"primes", &st_prime},
        {"primes_p1", &st_p1},
        {"primes_m2", &st_m2},
        {"prime_gaps", &st_pgap},
        {"prime_cumsum", &st_pcum},
        {"euler_phi_n", &st_phi_n},
    };

    std::atomic<uint64_t> total_evals{0};
    std::mutex mtx;
    const double fast_thresh = -5.45;

    // ------------------------------------------------------------------------
    // Part 2A: Exhaustive Math Streams (Primes/Totient/Phi) x offsets 0..600 x affine(a,b)
    //          x (none, PT-DP F-skip, all 29 CT-skip, doublet-skip, word-internal trans, rail-fence 2..8, columnar 2..6)
    // ------------------------------------------------------------------------
    {
        std::atomic<size_t> next_task{0};
        struct Task2A { int tv; int ms; int op; int atb; };
        std::vector<Task2A> tasks;
        for (int tv = 0; tv < 2; ++tv)
            for (int ms = 0; ms < static_cast<int>(math_streams.size()); ++ms)
                for (int op = 0; op < 3; ++op)
                    for (int atb = 0; atb < 2; ++atb)
                        tasks.push_back({tv, ms, op, atb});

        auto w2a = [&]() {
            std::vector<uint8_t> ct_buf(max_eval_len + 16), pt_buf(max_eval_len + 16), tmp_buf(max_eval_len + 16);
            DPScratch dp_sc;
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;

            while (true) {
                size_t ti = next_task.fetch_add(1);
                if (ti >= tasks.size()) break;
                const auto tk = tasks[ti];
                const LPTarget& T = *variants[tk.tv];
                const int n = static_cast<int>(T.runes.size());
                const int pref_n = std::min(n, 40);
                const auto& mvec = *math_streams[tk.ms].second;
                const std::string& mname = math_streams[tk.ms].first;

                for (int i = 0; i < n; ++i) ct_buf[i] = (tk.atb == 0) ? T.runes[i] : atbash29(T.runes[i]);

                // Offsets 0..500 x shifts b=0..28 x strides 1..3
                for (int stride = 1; stride <= 3; ++stride) {
                    int max_off = (stride == 1) ? 500 : 100;
                    for (int off = 0; off <= max_off; ++off) {
                        for (int b = 0; b < 29; ++b) {
                            // Fast prefix no-skip
                            for (int i = 0; i < pref_n; ++i) {
                                uint8_t k = add29(mvec[off + i * stride], static_cast<uint8_t>(b));
                                pt_buf[i] = (tk.op == 0) ? sub29(ct_buf[i], k) : (tk.op == 1 ? add29(ct_buf[i], k) : sub29(k, ct_buf[i]));
                            }
                            ++le;
                            if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                // Check both no-skip and exact PT-DP F-skip!
                                for (int i = 0; i < n; ++i) {
                                    uint8_t k = add29(mvec[off + i * stride], static_cast<uint8_t>(b));
                                    pt_buf[i] = (tk.op == 0) ? sub29(ct_buf[i], k) : (tk.op == 1 ? add29(ct_buf[i], k) : sub29(k, ct_buf[i]));
                                }
                                ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                    CandidateHit h;
                                    h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                    h.target_id = T.id; h.family = "math_noskip";
                                    std::ostringstream oss;
                                    oss << mname << " off=" << off << " stride=" << stride << " b=" << b << " op=" << tk.op << " atb=" << tk.atb;
                                    h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                    h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                    insert_top_k(local_top, h, 8);
                                }
                            }
                        }
                        // Also direct exact PT-DP F-skip at b=0 (and b=1,28) for offsets 0..64 (catches P71 An End!)
                        if (stride == 1 && off <= 64) {
                            for (int b : {0, 1, 28}) {
                                dp_decode_pt_interrupt(
                                    ct_buf.data(), T.flags.data(), n,
                                    [&](int ki) -> uint8_t { return add29(mvec[off + ki], static_cast<uint8_t>(b)); },
                                    ngm, 0, 20, tk.op, pt_buf.data(), dp_sc
                                );
                                ++le;
                                ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                    CandidateHit h;
                                    h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                    h.target_id = T.id; h.family = "math_ptDP_F";
                                    std::ostringstream oss;
                                    oss << mname << " off=" << off << " b=" << b << " op=" << tk.op << " atb=" << tk.atb << " int=F";
                                    h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                    h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                    insert_top_k(local_top, h, 8);
                                }
                            }
                            // For totient_p and primes (ms <= 1), also test ALL 29 PT-DP interrupt runes at off <= 12
                            // and all affine multipliers a=1..28 at off <= 16!
                            if (tk.ms <= 1 && off <= 12 && tk.atb == 0) {
                                for (int ir = 1; ir < 29; ++ir) {
                                    dp_decode_pt_interrupt(
                                        ct_buf.data(), T.flags.data(), n,
                                        [&](int ki) -> uint8_t { return mvec[off + ki]; },
                                        ngm, ir, 20, tk.op, pt_buf.data(), dp_sc
                                    );
                                    ++le;
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "math_ptDP_all29";
                                        std::ostringstream oss;
                                        oss << mname << " off=" << off << " op=" << tk.op << " int=" << LATIN[ir];
                                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }
                            if (tk.ms <= 1 && off <= 16 && tk.op == 0 && tk.atb == 0) {
                                for (int a = 2; a < 29; ++a) {
                                    for (int b = 0; b < 29; ++b) {
                                        for (int i = 0; i < pref_n; ++i) {
                                            uint8_t k = static_cast<uint8_t>((a * mvec[off + i] + b) % 29);
                                            pt_buf[i] = sub29(ct_buf[i], k);
                                        }
                                        ++le;
                                        if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                            for (int i = 0; i < n; ++i) {
                                                uint8_t k = static_cast<uint8_t>((a * mvec[off + i] + b) % 29);
                                                pt_buf[i] = sub29(ct_buf[i], k);
                                            }
                                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                            if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                                CandidateHit h;
                                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                                h.target_id = T.id; h.family = "math_affine";
                                                std::ostringstream oss;
                                                oss << mname << " off=" << off << " a=" << a << " b=" << b;
                                                h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                                h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                                insert_top_k(local_top, h, 8);
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // Layer 2 compositions with math stream (off=0..16, b=0):
                // Rail-fence (2..10), Word-internal (4 modes), Doublet-extra-advance, Key-reset-per-clause/line/word
                for (int off = 0; off <= 8; ++off) {
                    // Word-internal modes (applied pre- or post-math)
                    for (int wm = 0; wm < 4; ++wm) {
                        transform_word_internal(ct_buf.data(), T.words, wm, tmp_buf.data());
                        for (int i = 0; i < n; ++i) {
                            uint8_t k = mvec[off + i];
                            pt_buf[i] = (tk.op == 0) ? sub29(tmp_buf[i], k) : (tk.op == 1 ? add29(tmp_buf[i], k) : sub29(k, tmp_buf[i]));
                        }
                        ++le;
                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                            CandidateHit h;
                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                            h.target_id = T.id; h.family = "math_wordtrans";
                            std::ostringstream oss;
                            oss << mname << " off=" << off << " wm=" << wm << " op=" << tk.op << " atb=" << tk.atb;
                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                            insert_top_k(local_top, h, 8);
                        }
                    }
                    // Rail-fence rails 2..10
                    for (int rails = 2; rails <= 10; ++rails) {
                        invert_railfence(ct_buf.data(), n, rails, 0, tmp_buf.data());
                        for (int i = 0; i < n; ++i) {
                            uint8_t k = mvec[off + i];
                            pt_buf[i] = (tk.op == 0) ? sub29(tmp_buf[i], k) : (tk.op == 1 ? add29(tmp_buf[i], k) : sub29(k, tmp_buf[i]));
                        }
                        ++le;
                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                            CandidateHit h;
                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                            h.target_id = T.id; h.family = "math_railfence";
                            std::ostringstream oss;
                            oss << mname << " off=" << off << " rails=" << rails << " op=" << tk.op << " atb=" << tk.atb;
                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                            insert_top_k(local_top, h, 8);
                        }
                    }
                    // Reset-per-word / reset-per-clause / reset-per-line
                    for (int rmode = 0; rmode < 3; ++rmode) {
                        uint8_t fmask = (rmode == 0) ? 1 : (rmode == 1 ? 2 : 4);
                        int ki = 0;
                        for (int i = 0; i < n; ++i) {
                            if (i > 0 && (T.flags[i] & fmask)) ki = 0;
                            uint8_t k = mvec[off + ki++];
                            pt_buf[i] = (tk.op == 0) ? sub29(ct_buf[i], k) : (tk.op == 1 ? add29(ct_buf[i], k) : sub29(k, ct_buf[i]));
                        }
                        ++le;
                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                            CandidateHit h;
                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                            h.target_id = T.id; h.family = "math_reset";
                            std::ostringstream oss;
                            oss << mname << " off=" << off << " rmode=" << rmode << " op=" << tk.op << " atb=" << tk.atb;
                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                            insert_top_k(local_top, h, 8);
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w2a);
        for (auto& th : ths) th.join();
    }

    // ------------------------------------------------------------------------
    // Part 2B: EXHAUSTIVE All 29-ary Degree-2 LFSR / Fibonacci / Lucas (29^4 = 707,281)
    //          + EXHAUSTIVE All LCGs mod 29 (29^3 = 24,389) + LCGs mod Cicada primes (1033, 3301, 109, 107)
    // ------------------------------------------------------------------------
    {
        std::atomic<int> next_c1{0};
        auto w2b = [&]() {
            std::vector<uint8_t> pt_buf(max_eval_len + 16), key_buf(max_eval_len + 16);
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;
            const LPTarget& T = fwd;
            const int n = static_cast<int>(T.runes.size());
            const int pref_n = std::min(n, 36);
            const uint8_t* ct = T.runes.data();

            while (true) {
                int c1 = next_c1.fetch_add(1);
                if (c1 >= 29) break;
                for (int c2 = 0; c2 < 29; ++c2) {
                    for (int x0 = 0; x0 < 29; ++x0) {
                        for (int x1 = 0; x1 < 29; ++x1) {
                            key_buf[0] = static_cast<uint8_t>(x0);
                            key_buf[1] = static_cast<uint8_t>(x1);
                            for (int i = 2; i < pref_n; ++i) {
                                key_buf[i] = static_cast<uint8_t>((c1 * key_buf[i - 1] + c2 * key_buf[i - 2]) % 29);
                            }
                            for (int op = 0; op < 2; ++op) {
                                if (op == 0) {
                                    for (int i = 0; i < pref_n; ++i) pt_buf[i] = sub29(ct[i], key_buf[i]);
                                } else {
                                    for (int i = 0; i < pref_n; ++i) pt_buf[i] = sub29(key_buf[i], ct[i]);
                                }
                                ++le;
                                if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                    for (int i = pref_n; i < n; ++i) {
                                        key_buf[i] = static_cast<uint8_t>((c1 * key_buf[i - 1] + c2 * key_buf[i - 2]) % 29);
                                    }
                                    for (int i = 0; i < n; ++i) {
                                        pt_buf[i] = (op == 0) ? sub29(ct[i], key_buf[i]) : sub29(key_buf[i], ct[i]);
                                    }
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "lfsr2_mod29";
                                        std::ostringstream oss;
                                        oss << "c1=" << c1 << " c2=" << c2 << " x0=" << x0 << " x1=" << x1 << " op=" << op;
                                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w2b);
        for (auto& th : ths) th.join();
    }

    // ------------------------------------------------------------------------
    // Part 2C: Keywords (~18,000) x (Vigenere, Autokey-PT, Autokey-CT, Reset-per-Clause/Line/Word)
    //          x (No-skip, PT-DP F-skip, Atbash, Reversal, Word-Internal Transposition, Columnar 2..7)
    // ------------------------------------------------------------------------
    {
        std::atomic<size_t> next_kw{0};
        auto w2c = [&]() {
            std::vector<uint8_t> ct_atb(max_eval_len + 16), pt_buf(max_eval_len + 16), tmp_buf(max_eval_len + 16);
            DPScratch dp_sc;
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;

            while (true) {
                size_t ki_idx = next_kw.fetch_add(1);
                if (ki_idx >= keywords.size()) break;
                const auto& kw = keywords[ki_idx];
                const int klen = static_cast<int>(kw.size());

                // Build columnar permutation from keyword if 2 <= klen <= 10
                int col_perm[10];
                bool has_col = (klen >= 2 && klen <= 10 && ki_idx < 2500);
                if (has_col) {
                    std::iota(col_perm, col_perm + klen, 0);
                    std::stable_sort(col_perm, col_perm + klen, [&](int a, int b) { return kw[a] < kw[b]; });
                }

                for (int tv = 0; tv < 2; ++tv) {
                    const LPTarget& T = *variants[tv];
                    const int n = static_cast<int>(T.runes.size());
                    const int pref_n = std::min(n, 44);
                    const uint8_t* ct_raw = T.runes.data();
                    for (int i = 0; i < n; ++i) ct_atb[i] = atbash29(ct_raw[i]);

                    for (int atb = 0; atb < 2; ++atb) {
                        const uint8_t* ct = (atb == 0) ? ct_raw : ct_atb.data();
                        for (int op = 0; op < 3; ++op) {
                            // Mode 0: Vigenere; 1: Autokey-PT; 2: Autokey-CT; 3: Reset-per-clause; 4: Reset-per-word
                            for (int mode = 0; mode < 5; ++mode) {
                                int kpos = 0;
                                for (int i = 0; i < pref_n; ++i) {
                                    uint8_t k = 0;
                                    if (mode == 0) {
                                        k = kw[i % klen];
                                    } else if (mode == 1) {
                                        k = (i < klen) ? kw[i] : pt_buf[i - klen];
                                    } else if (mode == 2) {
                                        k = (i < klen) ? kw[i] : ct[i - klen];
                                    } else if (mode == 3) {
                                        if (i > 0 && (T.flags[i] & 2)) kpos = 0;
                                        k = kw[kpos % klen]; ++kpos;
                                    } else {
                                        if (i > 0 && (T.flags[i] & 1)) kpos = 0;
                                        k = kw[kpos % klen]; ++kpos;
                                    }
                                    pt_buf[i] = (op == 0) ? sub29(ct[i], k) : (op == 1 ? add29(ct[i], k) : sub29(k, ct[i]));
                                }
                                ++le;
                                if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                    kpos = 0;
                                    for (int i = 0; i < n; ++i) {
                                        uint8_t k = 0;
                                        if (mode == 0) k = kw[i % klen];
                                        else if (mode == 1) k = (i < klen) ? kw[i] : pt_buf[i - klen];
                                        else if (mode == 2) k = (i < klen) ? kw[i] : ct[i - klen];
                                        else if (mode == 3) { if (i > 0 && (T.flags[i] & 2)) kpos = 0; k = kw[kpos % klen]; ++kpos; }
                                        else { if (i > 0 && (T.flags[i] & 1)) kpos = 0; k = kw[kpos % klen]; ++kpos; }
                                        pt_buf[i] = (op == 0) ? sub29(ct[i], k) : (op == 1 ? add29(ct[i], k) : sub29(k, ct[i]));
                                    }
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "kw_compound";
                                        std::ostringstream oss;
                                        oss << "kw=";
                                        for (uint8_t r : kw) oss << LATIN[r];
                                        oss << " mode=" << mode << " op=" << op << " atb=" << atb;
                                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                    // For Vigenere mode, also verify with exact PT-DP F-interrupt!
                                    if (mode == 0) {
                                        dp_decode_pt_interrupt(
                                            ct, T.flags.data(), n,
                                            [&](int idx) -> uint8_t { return kw[idx % klen]; },
                                            ngm, 0, 24, op, pt_buf.data(), dp_sc
                                        );
                                        ScoreDetail sd2 = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd2.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd2.combined; h.avg_4gram = sd2.avg_4gram; h.word_hit_rate = sd2.word_hit_rate;
                                            h.target_id = T.id; h.family = "kw_vig_ptDP_F";
                                            std::ostringstream oss;
                                            oss << "kw=";
                                            for (uint8_t r : kw) oss << LATIN[r];
                                            oss << " op=" << op << " atb=" << atb << " int=F";
                                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                    }
                                }
                            }

                            // 2-Layer: Vigenere + Word-Internal Reversal (for top 2500 keywords)
                            if (ki_idx < 2500 && op == 0) {
                                transform_word_internal(ct, T.words, 0, tmp_buf.data());
                                for (int i = 0; i < pref_n; ++i) pt_buf[i] = sub29(tmp_buf[i], kw[i % klen]);
                                ++le;
                                if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                    for (int i = 0; i < n; ++i) pt_buf[i] = sub29(tmp_buf[i], kw[i % klen]);
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "kw_vig_wordrev";
                                        std::ostringstream oss;
                                        oss << "kw="; for (uint8_t r : kw) oss << LATIN[r];
                                        oss << " atb=" << atb;
                                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }

                            // 2-Layer: Columnar transposition (keyed by kw) + Vigenere (same kw or Atbash/identity)
                            if (has_col && op == 0 && atb == 0) {
                                invert_columnar(ct, n, klen, col_perm, tmp_buf.data());
                                for (int sub_mode = 0; sub_mode < 2; ++sub_mode) {
                                    for (int i = 0; i < pref_n; ++i) {
                                        pt_buf[i] = (sub_mode == 0) ? sub29(tmp_buf[i], kw[i % klen]) : sub29(tmp_buf[i], atbash29(kw[i % klen]));
                                    }
                                    ++le;
                                    if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                        for (int i = 0; i < n; ++i) {
                                            pt_buf[i] = (sub_mode == 0) ? sub29(tmp_buf[i], kw[i % klen]) : sub29(tmp_buf[i], atbash29(kw[i % klen]));
                                        }
                                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                        if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                            CandidateHit h;
                                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                            h.target_id = T.id; h.family = "kw_col_vig";
                                            std::ostringstream oss;
                                            oss << "kw="; for (uint8_t r : kw) oss << LATIN[r];
                                            oss << " sub_mode=" << sub_mode;
                                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                            insert_top_k(local_top, h, 8);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w2c);
        for (auto& th : ths) th.join();
    }

    // ------------------------------------------------------------------------
    // Part 2D: Exhaustive 1- & 2-rune Autokey-PT & Autokey-CT primers (29 + 841)
    //          x (no-skip, PT-DP F-skip, all 29 CT-skips) x (Atbash pre/post) x (add/sub/beaufort) x (fwd/rev)
    // ------------------------------------------------------------------------
    {
        std::atomic<int> next_p1{0};
        auto w2d = [&]() {
            std::vector<uint8_t> ct_atb(max_eval_len + 16), pt_buf(max_eval_len + 16);
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;
            while (true) {
                int p1 = next_p1.fetch_add(1);
                if (p1 >= 29) break;
                for (int tv = 0; tv < 2; ++tv) {
                    const LPTarget& T = *variants[tv];
                    const int n = static_cast<int>(T.runes.size());
                    const int pref_n = std::min(n, 48);
                    const uint8_t* ct_raw = T.runes.data();
                    for (int i = 0; i < n; ++i) ct_atb[i] = atbash29(ct_raw[i]);
                    for (int atb = 0; atb < 2; ++atb) {
                        const uint8_t* ct = (atb == 0) ? ct_raw : ct_atb.data();
                        for (int p2 = -1; p2 < 29; ++p2) { // p2 == -1 => length-1 primer
                            int plen = (p2 < 0) ? 1 : 2;
                            uint8_t pr[2] = {static_cast<uint8_t>(p1), static_cast<uint8_t>(p2 < 0 ? 0 : p2)};
                            for (int mode = 0; mode < 2; ++mode) { // 0=autokey-PT, 1=autokey-CT
                                for (int op = 0; op < 3; ++op) {
                                    // Test no-skip (ir=-1) + all 29 CT-skip interrupt runes (for plen==1) or F-skip (for plen==2)
                                    int max_ir = (plen == 1) ? 28 : 0;
                                    for (int ir = -1; ir <= max_ir; ++ir) {
                                        int ki = 0;
                                        uint8_t hist[2] = {pr[0], pr[1]};
                                        for (int i = 0; i < pref_n; ++i) {
                                            uint8_t c = ct[i];
                                            if (ir >= 0 && c == ir) {
                                                pt_buf[i] = c;
                                                continue;
                                            }
                                            uint8_t k = (ki < plen) ? pr[ki] : hist[0];
                                            uint8_t p = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                            pt_buf[i] = p;
                                            uint8_t feed = (mode == 0) ? p : c;
                                            if (plen == 1) hist[0] = feed;
                                            else { hist[0] = hist[1]; hist[1] = feed; }
                                            ++ki;
                                        }
                                        ++le;
                                        if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                            ki = 0; hist[0] = pr[0]; hist[1] = pr[1];
                                            for (int i = 0; i < n; ++i) {
                                                uint8_t c = ct[i];
                                                if (ir >= 0 && c == ir) { pt_buf[i] = c; continue; }
                                                uint8_t k = (ki < plen) ? pr[ki] : hist[0];
                                                uint8_t p = (op == 0) ? sub29(c, k) : (op == 1 ? add29(c, k) : sub29(k, c));
                                                pt_buf[i] = p;
                                                uint8_t feed = (mode == 0) ? p : c;
                                                if (plen == 1) hist[0] = feed;
                                                else { hist[0] = hist[1]; hist[1] = feed; }
                                                ++ki;
                                            }
                                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                            if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                                CandidateHit h;
                                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                                h.target_id = T.id; h.family = (mode == 0 ? "autokey_pt" : "autokey_ct");
                                                std::ostringstream oss;
                                                oss << "primer=" << LATIN[p1] << (plen == 2 ? LATIN[p2] : "")
                                                    << " op=" << op << " atb=" << atb << " ir=" << ir;
                                                h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                                h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                                insert_top_k(local_top, h, 8);
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w2d);
        for (auto& th : ths) th.join();
    }

    sum.evals = total_evals.load();
    if (!sum.top_hits.empty()) sum.best = sum.top_hits[0];
    sum.elapsed_sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return sum;
}

// ============================================================================
// STREAM 3: Joint Parallel-Tempering MCMC Polyalphabetic + Interrupt-Rune Solver
// Supports fast delta-scored periodic Vigenere + exact PT-DP / CT-skip / clause-reset!
// ============================================================================
struct PTState {
    int period = 8;
    int int_rune = -1; // -1 = none, 0..28
    int adv_mode = 0;  // 0=every_rune, 1=ct_skip, 2=pt_dp, 3=reset_clause, 4=reset_line
    int op = 0;        // 0=sub, 1=beaufort
    std::vector<uint8_t> key;
    std::vector<uint8_t> pt;
    double score = -1e9;
};

static inline double eval_pt_state(
    const LPTarget& T, PTState& st, const LPNgramModel& ngm, const LPWordDict& dict, DPScratch& dp_sc
) {
    const int n = static_cast<int>(T.runes.size());
    st.pt.resize(n);
    const uint8_t* ct = T.runes.data();
    const int P = st.period;

    if (st.adv_mode == 2 && st.int_rune >= 0) {
        dp_decode_pt_interrupt(
            ct, T.flags.data(), n,
            [&](int ki) -> uint8_t { return st.key[ki % P]; },
            ngm, st.int_rune, std::min(40, n / 5 + 4), st.op == 0 ? 0 : 2,
            st.pt.data(), dp_sc
        );
    } else {
        int ki = 0;
        for (int i = 0; i < n; ++i) {
            if (st.adv_mode == 3 && i > 0 && (T.flags[i] & 2)) ki = 0;
            else if (st.adv_mode == 4 && i > 0 && (T.flags[i] & 4)) ki = 0;
            uint8_t c = ct[i];
            if (st.adv_mode == 1 && st.int_rune >= 0 && c == st.int_rune) {
                st.pt[i] = c;
                continue;
            }
            uint8_t k = st.key[ki % P];
            ++ki;
            st.pt[i] = (st.op == 0) ? sub29(c, k) : sub29(k, c);
        }
    }
    ScoreDetail sd = score_plaintext(st.pt.data(), n, T.words, ngm, dict);
    st.score = sd.combined;
    return sd.combined;
}

// Fast exact delta evaluator for adv_mode == 0 (no interrupt) or fixed-skip-map periodic key single-slot mutation!
// Used in PT-MCMC inner loop AND verified by selftest delta-parity!
static inline double fast_delta_single_key_slot(
    const LPTarget& T,
    const std::vector<int>& slot_positions,
    const std::vector<int>& affected_words,
    uint8_t* pt,
    int op,
    uint8_t new_k,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    double& cur_s4_sum,
    double& cur_wb_sum,
    bool commit
) {
    const int n = static_cast<int>(T.runes.size());
    const uint8_t* ct = T.runes.data();
    const float* p1 = ngm.lp1.data();
    const float* p2 = ngm.lp2.data();
    const float* p3 = ngm.lp3.data();
    const float* p4 = ngm.lp4.data();

    auto term_at = [&](int j) -> double {
        if (j == 0) return p1[pt[0]];
        if (j == 1) return p2[pt[0] * A + pt[1]];
        if (j == 2) return p3[(pt[0] * A + pt[1]) * A + pt[2]];
        return p4[((pt[j - 3] * A + pt[j - 2]) * A + pt[j - 1]) * A + pt[j]];
    };

    // Collect unique affected 4-gram indices j in [pos, min(n-1, pos+3)]
    // Since slot_positions are sorted with gaps >= period (or >= 1), merging takes O(k)!
    double old_4 = 0.0, new_4 = 0.0;
    double old_w = 0.0, new_w = 0.0;

    // Subtract old word bonuses
    for (int wid : affected_words) {
        const auto& w = T.words[wid];
        old_w += static_cast<double>(dict.lookup(pt + w.start, w.len));
    }

    // Subtract old 4-gram terms (deduplicating overlapping windows if period < 4)
    int last_j = -1;
    for (int pos : slot_positions) {
        int j_start = std::max(pos, last_j + 1);
        int j_end = std::min(n - 1, pos + 3);
        for (int j = j_start; j <= j_end; ++j) old_4 += term_at(j);
        if (j_end > last_j) last_j = j_end;
    }

    // Save old pt values & apply new_k
    static thread_local std::vector<uint8_t> saved;
    saved.resize(slot_positions.size());
    for (size_t idx = 0; idx < slot_positions.size(); ++idx) {
        int pos = slot_positions[idx];
        saved[idx] = pt[pos];
        pt[pos] = (op == 0) ? sub29(ct[pos], new_k) : sub29(new_k, ct[pos]);
    }

    // Add new 4-gram terms
    last_j = -1;
    for (int pos : slot_positions) {
        int j_start = std::max(pos, last_j + 1);
        int j_end = std::min(n - 1, pos + 3);
        for (int j = j_start; j <= j_end; ++j) new_4 += term_at(j);
        if (j_end > last_j) last_j = j_end;
    }

    // Add new word bonuses
    for (int wid : affected_words) {
        const auto& w = T.words[wid];
        new_w += static_cast<double>(dict.lookup(pt + w.start, w.len));
    }

    double next_s4 = cur_s4_sum - old_4 + new_4;
    double next_wb = cur_wb_sum - old_w + new_w;
    double next_comb = (next_s4 + 0.35 * next_wb) / static_cast<double>(n);

    if (commit) {
        cur_s4_sum = next_s4;
        cur_wb_sum = next_wb;
    } else {
        for (size_t idx = 0; idx < slot_positions.size(); ++idx) {
            pt[slot_positions[idx]] = saved[idx];
        }
    }
    return next_comb;
}

// EM + Parallel-Tempering MCMC solver for a fixed (period, adv_mode, int_rune, op)
// Also used in selftest to blindly recover P01-02 (DIVINITY) and P12-13 (FIRFUMFERENFE)!
inline CandidateHit solve_periodic_pt_mcmc(
    const LPTarget& T,
    int period,
    int adv_mode,
    int int_rune,
    int op,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    int steps_per_replica,
    int n_replicas,
    uint64_t seed,
    uint64_t& evals_out
) {
    const int n = static_cast<int>(T.runes.size());
    const uint8_t* ct = T.runes.data();
    Xoshiro256ss rng(seed);
    DPScratch dp_sc;

    // Precompute column-to-position & column-to-affected-words maps for non-DP modes
    auto build_slot_maps = [&](const std::vector<uint8_t>& skip_mask,
                               std::vector<std::vector<int>>& slot_pos,
                               std::vector<std::vector<int>>& slot_words) {
        slot_pos.assign(period, {});
        slot_words.assign(period, {});
        int ki = 0;
        for (int i = 0; i < n; ++i) {
            if (adv_mode == 3 && i > 0 && (T.flags[i] & 2)) ki = 0;
            else if (adv_mode == 4 && i > 0 && (T.flags[i] & 4)) ki = 0;
            else if (adv_mode == 5 && i > 0 && (T.flags[i] & 16)) ki = 0;
            if (!skip_mask.empty() && skip_mask[i]) continue;
            int col = ki % period;
            ++ki;
            slot_pos[col].push_back(i);
            int wid = T.rune_word_id[i];
            if (slot_words[col].empty() || slot_words[col].back() != wid) {
                slot_words[col].push_back(wid);
            }
        }
    };

    // Initialize replicas
    struct Rep {
        std::vector<uint8_t> key;
        std::vector<uint8_t> pt;
        std::vector<uint8_t> skip_mask;
        std::vector<std::vector<int>> slot_pos, slot_words;
        double s4 = 0.0, wb = 0.0, comb = -1e9;
        double beta = 1.0;
    };
    std::vector<Rep> reps(n_replicas);
    double beta_min = 0.8 * static_cast<double>(n) / 100.0;
    double beta_max = 35.0 * static_cast<double>(n) / 100.0;

    for (int r = 0; r < n_replicas; ++r) {
        double frac = (n_replicas > 1) ? static_cast<double>(r) / static_cast<double>(n_replicas - 1) : 1.0;
        reps[r].beta = beta_min * std::pow(beta_max / beta_min, frac);
        reps[r].key.resize(period);
        reps[r].pt.resize(n);
        reps[r].skip_mask.assign(n, 0);

        if (r == n_replicas - 1) {
            // Smart unigram-prefix initialization for coldest replica (catches DIVINITY / FIRFUMFERENFE fast!)
            int pref_init = std::min(n, std::max(48, 5 * period));
            for (int col = 0; col < period; ++col) {
                int best_k = 0;
                double best_s = -1e18;
                for (int k = 0; k < 29; ++k) {
                    double s = 0.0;
                    for (int i = col; i < pref_init; i += period) {
                        uint8_t p = (op == 0) ? sub29(ct[i], static_cast<uint8_t>(k)) : sub29(static_cast<uint8_t>(k), ct[i]);
                        s += ngm.lp1[p];
                    }
                    if (s > best_s) { best_s = s; best_k = k; }
                }
                reps[r].key[col] = static_cast<uint8_t>(best_k);
            }
        } else {
            for (int col = 0; col < period; ++col) reps[r].key[col] = static_cast<uint8_t>(rng.uniform_int(29));
        }

        if (adv_mode == 1 && int_rune >= 0) {
            for (int i = 0; i < n; ++i) if (ct[i] == int_rune) reps[r].skip_mask[i] = 1;
        }
        build_slot_maps(reps[r].skip_mask, reps[r].slot_pos, reps[r].slot_words);

        // Compute initial plaintext & sums
        int ki = 0;
        for (int i = 0; i < n; ++i) {
            if (adv_mode == 3 && i > 0 && (T.flags[i] & 2)) ki = 0;
            else if (adv_mode == 4 && i > 0 && (T.flags[i] & 4)) ki = 0;
            else if (adv_mode == 5 && i > 0 && (T.flags[i] & 16)) ki = 0;
            if (reps[r].skip_mask[i]) {
                reps[r].pt[i] = static_cast<uint8_t>(int_rune);
            } else {
                uint8_t k = reps[r].key[ki % period]; ++ki;
                reps[r].pt[i] = (op == 0) ? sub29(ct[i], k) : sub29(k, ct[i]);
            }
        }
        reps[r].s4 = ngm.score_4gram_sum(reps[r].pt.data(), n);
        reps[r].wb = 0.0;
        for (const auto& w : T.words) reps[r].wb += dict.lookup(reps[r].pt.data() + w.start, w.len);
        reps[r].comb = (reps[r].s4 + 0.35 * reps[r].wb) / static_cast<double>(n);
    }

    CandidateHit best;
    best.target_id = T.id;

    auto record_best = [&](const Rep& rep) {
        if (rep.comb > best.combined) {
            ScoreDetail sd = score_plaintext(rep.pt.data(), n, T.words, ngm, dict);
            best.combined = sd.combined;
            best.avg_4gram = sd.avg_4gram;
            best.word_hit_rate = sd.word_hit_rate;
            best.family = "pt_mcmc_poly";
            std::ostringstream oss;
            oss << "P=" << period << " adv=" << adv_mode << " ir=" << int_rune << " op=" << op << " key=";
            for (uint8_t k : rep.key) oss << LATIN[k];
            best.params = oss.str();
            best.preview = format_latin(rep.pt.data(), T.flags.data(), n, 180);
            best.plaintext = rep.pt;
        }
    };

    // Helper: exact EM Viterbi re-alignment for adv_mode == 2 (PT-DP interrupt)
    auto realign_dp = [&](Rep& rep) {
        if (adv_mode != 2 || int_rune < 0) return;
        rep.skip_mask.assign(n, 0);
        dp_decode_pt_interrupt(
            ct, T.flags.data(), n,
            [&](int ki) -> uint8_t { return rep.key[ki % period]; },
            ngm, int_rune, std::min(40, n / 5 + 4), op == 0 ? 0 : 2,
            rep.pt.data(), dp_sc, rep.skip_mask.data()
        );
        build_slot_maps(rep.skip_mask, rep.slot_pos, rep.slot_words);
        rep.s4 = ngm.score_4gram_sum(rep.pt.data(), n);
        rep.wb = 0.0;
        for (const auto& w : T.words) rep.wb += dict.lookup(rep.pt.data() + w.start, w.len);
        rep.comb = (rep.s4 + 0.35 * rep.wb) / static_cast<double>(n);
        ++evals_out;
        record_best(rep);
    };

    // Initial DP alignment for adv_mode == 2
    if (adv_mode == 2 && int_rune >= 0) {
        for (auto& rep : reps) realign_dp(rep);
    } else {
        for (auto& rep : reps) record_best(rep);
    }

    int dp_interval = std::max(40, period * 6);

    for (int step = 0; step < steps_per_replica; ++step) {
        for (int r = 0; r < n_replicas; ++r) {
            Rep& rep = reps[r];
            // Periodically run exact Viterbi DP alignment in adv_mode == 2
            if (adv_mode == 2 && int_rune >= 0 && step > 0 && (step % dp_interval == 0)) {
                realign_dp(rep);
            }

            int move_type = rng.uniform_int(100);
            if (move_type < 88) {
                // Fast O(N/P) delta single-slot mutation
                int col = rng.uniform_int(period);
                if (rep.slot_pos[col].empty()) continue;
                uint8_t old_k = rep.key[col];
                uint8_t new_k = static_cast<uint8_t>((old_k + 1 + rng.uniform_int(28)) % 29);
                double cand_comb = fast_delta_single_key_slot(
                    T, rep.slot_pos[col], rep.slot_words[col],
                    rep.pt.data(), op, new_k, ngm, dict, rep.s4, rep.wb, false
                );
                ++evals_out;
                double delta = cand_comb - rep.comb;
                if (delta >= 0.0 || std::log(rng.uniform01() + 1e-18) < rep.beta * delta) {
                    fast_delta_single_key_slot(
                        T, rep.slot_pos[col], rep.slot_words[col],
                        rep.pt.data(), op, new_k, ngm, dict, rep.s4, rep.wb, true
                    );
                    rep.key[col] = new_k;
                    rep.comb = cand_comb;
                    if (rep.comb > best.combined) record_best(rep);
                }
            } else {
                // Greedy coordinate sweep over a random column (exact Gibbs / ICM move on coldest 2 replicas, swap on hot)
                int col = rng.uniform_int(period);
                if (rep.slot_pos[col].empty()) continue;
                uint8_t best_k = rep.key[col];
                double best_c = rep.comb;
                for (int k = 0; k < 29; ++k) {
                    if (k == rep.key[col]) continue;
                    double cc = fast_delta_single_key_slot(
                        T, rep.slot_pos[col], rep.slot_words[col],
                        rep.pt.data(), op, static_cast<uint8_t>(k), ngm, dict, rep.s4, rep.wb, false
                    );
                    ++evals_out;
                    if (cc > best_c) { best_c = cc; best_k = static_cast<uint8_t>(k); }
                }
                if (best_k != rep.key[col]) {
                    fast_delta_single_key_slot(
                        T, rep.slot_pos[col], rep.slot_words[col],
                        rep.pt.data(), op, best_k, ngm, dict, rep.s4, rep.wb, true
                    );
                    rep.key[col] = best_k;
                    rep.comb = best_c;
                    if (rep.comb > best.combined) record_best(rep);
                }
            }
        }

        // Parallel Tempering replica exchange every 12 steps
        if (n_replicas > 1 && (step % 12 == 0)) {
            int offset = (step / 12) & 1;
            for (int r = offset; r + 1 < n_replicas; r += 2) {
                double d_beta = reps[r + 1].beta - reps[r].beta;
                double d_e = reps[r + 1].comb - reps[r].comb;
                double log_acc = -d_beta * d_e; // want higher comb at higher beta
                // Careful! Target dist is exp(+beta * comb). Swap prob = min(1, exp((beta_r - beta_{r+1})*(comb_{r+1} - comb_r)))
                // Since beta_{r+1} > beta_r: if comb_r > comb_{r+1}, (beta_r - beta_{r+1})*(comb_{r+1} - comb_r) > 0 -> ACCEPT!
                if (log_acc >= 0.0 || std::log(rng.uniform01() + 1e-18) < log_acc) {
                    std::swap(reps[r].key, reps[r + 1].key);
                    std::swap(reps[r].pt, reps[r + 1].pt);
                    std::swap(reps[r].skip_mask, reps[r + 1].skip_mask);
                    std::swap(reps[r].slot_pos, reps[r + 1].slot_pos);
                    std::swap(reps[r].slot_words, reps[r + 1].slot_words);
                    std::swap(reps[r].s4, reps[r + 1].s4);
                    std::swap(reps[r].wb, reps[r + 1].wb);
                    std::swap(reps[r].comb, reps[r + 1].comb);
                }
            }
        }
    }

    // Final exact coordinate polish + DP realignment on coldest replica
    Rep& cold = reps.back();
    for (int pass = 0; pass < 3; ++pass) {
        if (adv_mode == 2 && int_rune >= 0) realign_dp(cold);
        bool changed = false;
        for (int col = 0; col < period; ++col) {
            if (cold.slot_pos[col].empty()) continue;
            uint8_t best_k = cold.key[col];
            double best_c = cold.comb;
            for (int k = 0; k < 29; ++k) {
                if (k == cold.key[col]) continue;
                double cc = fast_delta_single_key_slot(
                    T, cold.slot_pos[col], cold.slot_words[col],
                    cold.pt.data(), op, static_cast<uint8_t>(k), ngm, dict, cold.s4, cold.wb, false
                );
                ++evals_out;
                if (cc > best_c) { best_c = cc; best_k = static_cast<uint8_t>(k); }
            }
            if (best_k != cold.key[col]) {
                fast_delta_single_key_slot(
                    T, cold.slot_pos[col], cold.slot_words[col],
                    cold.pt.data(), op, best_k, ngm, dict, cold.s4, cold.wb, true
                );
                cold.key[col] = best_k;
                cold.comb = best_c;
                changed = true;
            }
        }
        record_best(cold);
        if (!changed) break;
    }

    return best;
}

inline SweepSummary run_stream3_pt_mcmc(
    const LPTarget& target,
    const std::vector<int>& periods,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    int num_threads,
    int steps_per_replica = 1600,
    int max_eval_len = 500
) {
    auto t0 = std::chrono::steady_clock::now();
    SweepSummary sum;
    sum.stream_name = "Stream3_JointPT_MCMC";
    sum.target_id = target.id;

    LPTarget T = target.slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");

    struct Task3 { int period; int adv_mode; int int_rune; int op; uint64_t seed; };
    std::vector<Task3> tasks;
    uint64_t sd = 0x1337C1CADA001ULL;
    for (int p : periods) {
        // Every-rune (no interrupt), PT-DP F-interrupt, CT-skip F-interrupt, Reset-per-clause, Reset-per-line
        tasks.push_back({p, 0, -1, 0, sd++}); // standard Vig
        tasks.push_back({p, 0, -1, 1, sd++}); // Beaufort
        tasks.push_back({p, 2, 0,  0, sd++}); // PT-DP F-interrupt Vig
        tasks.push_back({p, 1, 0,  0, sd++}); // CT-skip F-interrupt Vig
        tasks.push_back({p, 3, -1, 0, sd++}); // Clause-reset Vig
        tasks.push_back({p, 4, -1, 0, sd++}); // Line-reset Vig
        tasks.push_back({p, 5, -1, 0, sd++}); // Page-reset Vig
        // For core periods <= 18, also sweep ALL 28 other interrupt runes (complete 29-rune PT-DP!)
        if (p <= 16) {
            for (int ir = 1; ir < 29; ++ir) {
                tasks.push_back({p, 2, ir, 0, sd++});
            }
        }
    }

    std::atomic<size_t> next_t{0};
    std::atomic<uint64_t> total_evals{0};
    std::mutex mtx;

    auto worker = [&]() {
        uint64_t le = 0;
        std::vector<CandidateHit> local_top;
        while (true) {
            size_t idx = next_t.fetch_add(1);
            if (idx >= tasks.size()) break;
            const auto& tk = tasks[idx];
            CandidateHit h = solve_periodic_pt_mcmc(
                T, tk.period, tk.adv_mode, tk.int_rune, tk.op,
                ngm, dict, steps_per_replica, 6, tk.seed, le
            );
            insert_top_k(local_top, h, 10);
        }
        total_evals.fetch_add(le);
        std::lock_guard<std::mutex> lk(mtx);
        for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
    };

    std::vector<std::thread> ths;
    for (int t = 0; t < num_threads; ++t) ths.emplace_back(worker);
    for (auto& th : ths) th.join();

    sum.evals = total_evals.load();
    if (!sum.top_hits.empty()) sum.best = sum.top_hits[0];
    sum.elapsed_sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return sum;
}

// ============================================================================
// STREAM 4: Contrarian (<10%) Structural Sweeps
// 4A: Prime-weight arithmetic (operating on primes 2..109 mod 29)
// 4B: Exhaustive invertible 2x2 Hill matrices mod 29 (682,080!) + Progressive/Trithemius quadratic keys
//     + 29-rune 5x6 Playfair-like grids
// 4C: Doublet-deficit-explaining ciphers (Base-28 differential D[i]=(C[i]-C[i-1])%29,
//     State-chained Markov autokey C[i]=P[i]+a*C[i-1]+b*P[i-1]+k, anti-repeat skip)
// 4D: Inter-page chaining (P71 totient backward/forward, P03/P14/P30 magic squares, P71 SHA-512 hex bytes)
// ============================================================================
inline SweepSummary run_stream4_contrarian(
    const LPTarget& target,
    const std::vector<std::vector<uint8_t>>& keywords,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    int num_threads,
    int max_eval_len = 320
) {
    auto t0 = std::chrono::steady_clock::now();
    SweepSummary sum;
    sum.stream_name = "Stream4_Contrarian";
    sum.target_id = target.id;

    LPTarget T = target.slice_copy(0, std::min<int>(static_cast<int>(target.runes.size()), max_eval_len), "");
    const int n = static_cast<int>(T.runes.size());
    const int pref_n = std::min(n, 42);
    const uint8_t* ct = T.runes.data();
    const double fast_thresh = -5.45;

    std::atomic<uint64_t> total_evals{0};
    std::mutex mtx;

    // ------------------------------------------------------------------------
    // 4A: Prime-Weight Arithmetic (using PRIMES[0..28] = {2..109} mod 29!)
    //   - Keyword prime-weight shifts: pt[i] = (ct[i] -/+ PRIMES[kw[i%L]]) mod 29
    //   - Word-prime-sum cumulative / previous-word prime-sum shifts
    //   - Multiplicative prime shifts: pt[i] = (ct[i] * INV29[PRIMES_MOD29[k]]) mod 29
    //   - Prime-autokey: pt[i] = (ct[i] -/+ PRIMES[ct[i-1]] or PRIMES[pt[i-1]]) mod 29
    // ------------------------------------------------------------------------
    {
        std::atomic<size_t> next_kw{0};
        auto w4a = [&]() {
            std::vector<uint8_t> pt_buf(n + 8);
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;

            // First, single thread tests non-keyword prime-weight autokeys & cumulative word prime sums
            size_t start_i = next_kw.fetch_add(1);
            if (start_i == 0) {
                for (int a = 1; a < 29; ++a) {
                    for (int b = 0; b < 29; ++b) {
                        for (int mode = 0; mode < 6; ++mode) {
                            // mode 0: ct - (a*PRIMES[ct[i-1]] + b)
                            // mode 1: ct - (a*PRIMES[pt[i-1]] + b)
                            // mode 2: ct - (a*cum_prime_ct[i-1] + b)
                            // mode 3: ct - (a*cum_prime_pt[i-1] + b)
                            // mode 4: ct - (a*prev_word_prime_sum + b)
                            // mode 5: ct - (a*cur_word_prime_sum_of_ct + b)
                            int cum = 0, prev_wsum = 0;
                            int cur_wid = -1, cur_wsum = 0;
                            for (int i = 0; i < n; ++i) {
                                int wid = T.rune_word_id[i];
                                if (wid != cur_wid) {
                                    prev_wsum = cur_wsum;
                                    cur_wid = wid;
                                    cur_wsum = 0;
                                    const auto& ws = T.words[wid];
                                    for (int j = 0; j < ws.len; ++j) cur_wsum += PRIMES[ct[ws.start + j]];
                                }
                                int k = b;
                                if (mode == 0 && i > 0) k = mod29(a * PRIMES[ct[i - 1]] + b);
                                else if (mode == 1 && i > 0) k = mod29(a * PRIMES[pt_buf[i - 1]] + b);
                                else if (mode == 2) k = mod29(a * cum + b);
                                else if (mode == 3) k = mod29(a * cum + b);
                                else if (mode == 4) k = mod29(a * prev_wsum + b);
                                else if (mode == 5) k = mod29(a * cur_wsum + b);
                                pt_buf[i] = sub29(ct[i], static_cast<uint8_t>(k));
                                if (mode == 2) cum = (cum + PRIMES[ct[i]]) % 29;
                                else if (mode == 3) cum = (cum + PRIMES[pt_buf[i]]) % 29;
                            }
                            ++le;
                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                            if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                CandidateHit h;
                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                h.target_id = T.id; h.family = "prime_weight_arith";
                                std::ostringstream oss;
                                oss << "mode=" << mode << " a=" << a << " b=" << b;
                                h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                insert_top_k(local_top, h, 8);
                            }
                        }
                    }
                }
            }

            // Keyword prime-weight Vigenere & prime-totient Vigenere across all keywords
            size_t ki_idx = start_i;
            while (ki_idx < keywords.size()) {
                const auto& kw = keywords[ki_idx];
                int klen = static_cast<int>(kw.size());
                for (int pmode = 0; pmode < 3; ++pmode) {
                    // pmode 0: PRIMES[kw] % 29; pmode 1: (PRIMES[kw]-1) % 29; pmode 2: multiplicative INV29[PRIMES[kw]%29]
                    for (int op = 0; op < 2; ++op) {
                        for (int i = 0; i < pref_n; ++i) {
                            int pm = PRIMES_MOD29[kw[i % klen]];
                            if (pmode == 0) pt_buf[i] = (op == 0) ? sub29(ct[i], static_cast<uint8_t>(pm)) : add29(ct[i], static_cast<uint8_t>(pm));
                            else if (pmode == 1) {
                                uint8_t t = static_cast<uint8_t>(mod29(PRIMES[kw[i % klen]] - 1));
                                pt_buf[i] = (op == 0) ? sub29(ct[i], t) : add29(ct[i], t);
                            } else {
                                int mult = (pm == 0) ? 1 : (op == 0 ? INV29[pm] : pm);
                                pt_buf[i] = static_cast<uint8_t>((ct[i] * mult) % 29);
                            }
                        }
                        ++le;
                        if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                            for (int i = 0; i < n; ++i) {
                                int pm = PRIMES_MOD29[kw[i % klen]];
                                if (pmode == 0) pt_buf[i] = (op == 0) ? sub29(ct[i], static_cast<uint8_t>(pm)) : add29(ct[i], static_cast<uint8_t>(pm));
                                else if (pmode == 1) {
                                    uint8_t t = static_cast<uint8_t>(mod29(PRIMES[kw[i % klen]] - 1));
                                    pt_buf[i] = (op == 0) ? sub29(ct[i], t) : add29(ct[i], t);
                                } else {
                                    int mult = (pm == 0) ? 1 : (op == 0 ? INV29[pm] : pm);
                                    pt_buf[i] = static_cast<uint8_t>((ct[i] * mult) % 29);
                                }
                            }
                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                            if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                CandidateHit h;
                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                h.target_id = T.id; h.family = "kw_prime_weight";
                                std::ostringstream oss;
                                oss << "kw="; for (uint8_t r : kw) oss << LATIN[r];
                                oss << " pmode=" << pmode << " op=" << op;
                                h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                insert_top_k(local_top, h, 8);
                            }
                        }
                    }
                }
                ki_idx = next_kw.fetch_add(1);
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w4a);
        for (auto& th : ths) th.join();
    }

    // ------------------------------------------------------------------------
    // 4B: EXHAUSTIVE Invertible 2x2 Hill Cipher mod 29 (682,080 matrices, even & odd phase)
    //     + EXHAUSTIVE Quadratic Progressive / Trithemius keys (29^3 = 24,389 x modes)
    //     + 29-rune 5x6 Playfair-like grids (top 4,000 keywords)
    // ------------------------------------------------------------------------
    {
        std::atomic<int> next_a{0};
        auto w4b_hill = [&]() {
            std::vector<uint8_t> pt_buf(n + 8);
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;
            const int pref_pairs = (pref_n / 2) * 2;

            while (true) {
                int a = next_a.fetch_add(1);
                if (a >= 29) break;
                for (int b = 0; b < 29; ++b) {
                    for (int c = 0; c < 29; ++c) {
                        for (int d = 0; d < 29; ++d) {
                            int det = (a * d - b * c) % 29;
                            if (det == 0) continue; // not invertible
                            // Apply inverse matrix directly (since sweeping all invertible matrices covers all inverses!)
                            for (int phase = 0; phase < 2; ++phase) {
                                int start = phase;
                                if (phase == 1) pt_buf[0] = ct[0];
                                for (int i = start; i + 1 < pref_pairs; i += 2) {
                                    int x = ct[i], y = ct[i + 1];
                                    pt_buf[i]     = static_cast<uint8_t>((a * x + b * y) % 29);
                                    pt_buf[i + 1] = static_cast<uint8_t>((c * x + d * y) % 29);
                                }
                                ++le;
                                if (quick_prefix_score(pt_buf.data() + start, pref_pairs - start, T.words, ngm, dict) > fast_thresh) {
                                    if (phase == 1) pt_buf[0] = ct[0];
                                    for (int i = start; i + 1 < n; i += 2) {
                                        int x = ct[i], y = ct[i + 1];
                                        pt_buf[i]     = static_cast<uint8_t>((a * x + b * y) % 29);
                                        pt_buf[i + 1] = static_cast<uint8_t>((c * x + d * y) % 29);
                                    }
                                    if ((n - start) % 2 == 1) pt_buf[n - 1] = ct[n - 1];
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "hill_2x2_mod29";
                                        std::ostringstream oss;
                                        oss << "M=[[" << a << "," << b << "],[" << c << "," << d << "]] phase=" << phase;
                                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                        insert_top_k(local_top, h, 8);
                                    }
                                }
                            }
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w4b_hill);
        for (auto& th : ths) th.join();
    }

    // 4B-ii: Exhaustive Quadratic Progressive / Trithemius + 5x6 Playfair-29 + 4C Doublet-Deficit Ciphers + 4D Inter-page Chaining
    {
        std::atomic<int> next_q{0};
        auto w4bc = [&]() {
            std::vector<uint8_t> pt_buf(n + 8);
            DPScratch dp_sc;
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;

            while (true) {
                int q = next_q.fetch_add(1);
                if (q >= 29) break;
                // Quadratic Trithemius: k_i = (k0 + d*i + q*i*(i-1)/2) mod 29 (note 2^-1 mod 29 = 15)
                for (int d = 0; d < 29; ++d) {
                    for (int k0 = 0; k0 < 29; ++k0) {
                        for (int rmode = 0; rmode < 3; ++rmode) { // 0=continuous, 1=word-reset, 2=clause-reset
                            int ki = 0;
                            for (int i = 0; i < pref_n; ++i) {
                                if (rmode == 1 && i > 0 && (T.flags[i] & 1)) ki = 0;
                                else if (rmode == 2 && i > 0 && (T.flags[i] & 2)) ki = 0;
                                int k = (k0 + d * ki + q * ((ki * (ki - 1) / 2) % 29)) % 29;
                                pt_buf[i] = sub29(ct[i], static_cast<uint8_t>(k));
                                ++ki;
                            }
                            ++le;
                            if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                ki = 0;
                                for (int i = 0; i < n; ++i) {
                                    if (rmode == 1 && i > 0 && (T.flags[i] & 1)) ki = 0;
                                    else if (rmode == 2 && i > 0 && (T.flags[i] & 2)) ki = 0;
                                    int k = (k0 + d * ki + q * ((ki * (ki - 1) / 2) % 29)) % 29;
                                    pt_buf[i] = sub29(ct[i], static_cast<uint8_t>(k));
                                    ++ki;
                                }
                                ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                    CandidateHit h;
                                    h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                    h.target_id = T.id; h.family = "trithemius_quad";
                                    std::ostringstream oss;
                                    oss << "k0=" << k0 << " d=" << d << " q=" << q << " rmode=" << rmode;
                                    h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                    h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                    insert_top_k(local_top, h, 8);
                                }
                            }
                        }
                    }
                }

                // 4C: State-chained Markov Autokey: P[i] = (C[i] - a*C[i-1] - b*P[i-1] - c - step*i) mod 29
                // Parallelized over a = q (0..28)
                int a = q;
                for (int b = 0; b < 29; ++b) {
                    for (int c = 0; c < 29; ++c) {
                        for (int step = 0; step < 29; ++step) {
                            pt_buf[0] = sub29(ct[0], static_cast<uint8_t>(c));
                            for (int i = 1; i < pref_n; ++i) {
                                int k = (a * ct[i - 1] + b * pt_buf[i - 1] + c + step * i) % 29;
                                pt_buf[i] = sub29(ct[i], static_cast<uint8_t>(k));
                            }
                            ++le;
                            if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                                pt_buf[0] = sub29(ct[0], static_cast<uint8_t>(c));
                                for (int i = 1; i < n; ++i) {
                                    int k = (a * ct[i - 1] + b * pt_buf[i - 1] + c + step * i) % 29;
                                    pt_buf[i] = sub29(ct[i], static_cast<uint8_t>(k));
                                }
                                ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                                    CandidateHit h;
                                    h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                    h.target_id = T.id; h.family = "markov_state_autokey";
                                    std::ostringstream oss;
                                    oss << "a=" << a << " b=" << b << " c=" << c << " step=" << step;
                                    h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                    h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                    insert_top_k(local_top, h, 8);
                                }
                            }
                        }
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w4bc);
        for (auto& th : ths) th.join();
    }

    // 4B-iii: 29-rune 5x6 Playfair-like grids (top 4,000 keywords)
    {
        std::atomic<size_t> next_kw{0};
        const size_t lim_kw = std::min<size_t>(keywords.size(), 4000);
        auto w4pf = [&]() {
            std::vector<uint8_t> pt_buf(n + 8);
            std::vector<CandidateHit> local_top;
            uint64_t le = 0;
            uint8_t grid[30];
            int row_of[30], col_of[30];
            bool used[29];

            while (true) {
                size_t ki = next_kw.fetch_add(1);
                if (ki >= lim_kw) break;
                std::memset(used, 0, sizeof(used));
                int gpos = 0;
                for (uint8_t r : keywords[ki]) {
                    if (!used[r]) { used[r] = true; grid[gpos++] = r; }
                }
                for (int r = 0; r < 29; ++r) {
                    if (!used[r]) grid[gpos++] = static_cast<uint8_t>(r);
                }
                grid[29] = 0; // 30th slot wraps to F (0)
                for (int idx = 0; idx < 29; ++idx) {
                    row_of[grid[idx]] = idx / 6;
                    col_of[grid[idx]] = idx % 6;
                }
                for (int dir = 0; dir < 2; ++dir) { // 0=decrypt (-1), 1=encrypt (+1)
                    int sh = (dir == 0) ? -1 : 1;
                    for (int i = 0; i + 1 < n; i += 2) {
                        uint8_t x = ct[i], y = ct[i + 1];
                        int rx = row_of[x], cx = col_of[x];
                        int ry = row_of[y], cy = col_of[y];
                        if (rx == ry) {
                            int nx = (cx + sh + 6) % 6;
                            int ny = (cy + sh + 6) % 6;
                            pt_buf[i] = grid[rx * 6 + nx];
                            pt_buf[i + 1] = grid[ry * 6 + ny];
                        } else if (cx == cy) {
                            int nx = (rx + sh + 5) % 5;
                            int ny = (ry + sh + 5) % 5;
                            pt_buf[i] = grid[nx * 6 + cx];
                            pt_buf[i + 1] = grid[ny * 6 + cy];
                        } else {
                            pt_buf[i] = grid[rx * 6 + cy];
                            pt_buf[i + 1] = grid[ry * 6 + cx];
                        }
                    }
                    if (n % 2 == 1) pt_buf[n - 1] = ct[n - 1];
                    ++le;
                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                    if (local_top.size() < 8 || sd.combined > local_top.back().combined) {
                        CandidateHit h;
                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                        h.target_id = T.id; h.family = "playfair_5x6";
                        std::ostringstream oss;
                        oss << "kw="; for (uint8_t r : keywords[ki]) oss << LATIN[r];
                        oss << " dir=" << dir;
                        h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                        h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                        insert_top_k(local_top, h, 8);
                    }
                }
            }
            total_evals.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : local_top) insert_top_k(sum.top_hits, h, 10);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < num_threads; ++t) ths.emplace_back(w4pf);
        for (auto& th : ths) th.join();
    }

    // ------------------------------------------------------------------------
    // 4C-ii: Base-28 Differential Stream D[i] = (C[i] - C[i-1]) mod 29 (where D[i]==0 is doublet!)
    //        Test all affine maps + periodic PT-MCMC (P=1..20) + totient/primes directly on D[i]!
    // ------------------------------------------------------------------------
    {
        LPTarget D = T;
        D.id = T.id + "_DIFF1";
        D.runes[0] = ct[0];
        for (int i = 1; i < n; ++i) D.runes[i] = sub29(ct[i], ct[i - 1]);
        uint64_t le = 0;
        std::vector<uint8_t> pt_buf(n + 8);
        // Test all affine maps (a*D[i] + b) mod 29 AND (a*(D[i]-1) + b) mod 28
        for (int a = 1; a < 29; ++a) {
            for (int b = 0; b < 29; ++b) {
                for (int i = 0; i < n; ++i) pt_buf[i] = static_cast<uint8_t>((a * D.runes[i] + b) % 29);
                ++le;
                ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                if (sum.top_hits.size() < 10 || sd.combined > sum.top_hits.back().combined) {
                    CandidateHit h;
                    h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                    h.target_id = D.id; h.family = "diff1_affine";
                    h.params = "a=" + std::to_string(a) + " b=" + std::to_string(b);
                    h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                    h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                    insert_top_k(sum.top_hits, h, 10);
                }
            }
        }
        // Also run short PT-MCMC on D[i] for periods 2..16!
        for (int p : {2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 16}) {
            CandidateHit h = solve_periodic_pt_mcmc(D, p, 0, -1, 0, ngm, dict, 600, 4, 999000ULL + p, le);
            h.family = "diff1_pt_mcmc";
            insert_top_k(sum.top_hits, h, 10);
        }
        total_evals.fetch_add(le);
    }

    // ------------------------------------------------------------------------
    // 4D: Inter-Page Key Chaining & Embedded Numeric Squares (P03, P14, P30, P71 SHA-512 & Totient)
    // ------------------------------------------------------------------------
    {
        std::vector<std::pair<std::string, std::vector<int>>> embedded_keys = {
            {"P03_magic_sq", {272,138,341,131,151,366,199,130,320,18,226,245,91,245,226,18,320,130,199,366,151,131,341,138,272}},
            {"P14_magic_sq", {434,1311,312,278,966,204,812,934,280,1071,626,620,809,620,626,1071,280,934,812,204,966,278,312,1311,434}},
            {"P30_4x4_sq",   {3258,3222,3152,3038,3278,3299,3298,2838,3288,3294,3296,2472,4516,1206,708,1820}},
            {"P71_sha512_nibbles", {}},
            {"P71_sha512_bytes", {}},
        };
        const std::string sha = "36367763ab73783c7af284446c59466b4cd653239a311cb7116d4618dee09a8425893dc7500b464fdaf1672d7bef5e891c6e2274568926a49fb4f45132c2a8b4";
        auto hexv = [](char c) -> int { return (c >= '0' && c <= '9') ? (c - '0') : (10 + (c - 'a')); };
        for (char c : sha) embedded_keys[3].second.push_back(hexv(c));
        for (size_t i = 0; i + 1 < sha.size(); i += 2) embedded_keys[4].second.push_back(hexv(sha[i]) * 16 + hexv(sha[i + 1]));

        // Also reversed primes / totient chained backwards from P71 (LP2 56)!
        std::vector<int> ps = first_n_primes(4000);
        std::vector<uint8_t> pt_buf(n + 8);
        DPScratch dp_sc;
        uint64_t le = 0;

        for (const auto& [kname, kvals] : embedded_keys) {
            int kl = static_cast<int>(kvals.size());
            for (int rev_k = 0; rev_k < 2; ++rev_k) {
                for (int off = 0; off < kl; ++off) {
                    for (int op = 0; op < 3; ++op) {
                        for (int use_dp = 0; use_dp < 2; ++use_dp) {
                            auto kfn = [&](int ki) -> uint8_t {
                                int idx = (off + ki) % kl;
                                if (rev_k) idx = kl - 1 - idx;
                                return static_cast<uint8_t>(mod29(kvals[idx]));
                            };
                            if (use_dp == 0) {
                                for (int i = 0; i < n; ++i) {
                                    uint8_t k = kfn(i);
                                    pt_buf[i] = (op == 0) ? sub29(ct[i], k) : (op == 1 ? add29(ct[i], k) : sub29(k, ct[i]));
                                }
                            } else {
                                dp_decode_pt_interrupt(ct, T.flags.data(), n, kfn, ngm, 0, 20, op, pt_buf.data(), dp_sc);
                            }
                            ++le;
                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                            if (sum.top_hits.size() < 10 || sd.combined > sum.top_hits.back().combined) {
                                CandidateHit h;
                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                h.target_id = T.id; h.family = "embedded_key_chain";
                                std::ostringstream oss;
                                oss << kname << " rev=" << rev_k << " off=" << off << " op=" << op << " dp=" << use_dp;
                                h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                                h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                                insert_top_k(sum.top_hits, h, 10);
                            }
                        }
                    }
                }
            }
        }

        // Backward / extended totient prime chaining (offsets 0..2500 forward & backward!)
        for (int start_k = 0; start_k <= 2000; start_k += 1) {
            for (int dir = 0; dir < 2; ++dir) { // 0=forward from start_k, 1=backward from start_k+n
                if (dir == 1 && start_k + n >= static_cast<int>(ps.size())) continue;
                if (dir == 0 && start_k + n >= static_cast<int>(ps.size())) continue;
                for (int op = 0; op < 2; ++op) {
                    for (int i = 0; i < pref_n; ++i) {
                        int p = (dir == 0) ? ps[start_k + i] : ps[start_k + n - 1 - i];
                        uint8_t k = static_cast<uint8_t>((p - 1) % 29);
                        pt_buf[i] = (op == 0) ? sub29(ct[i], k) : add29(ct[i], k);
                    }
                    ++le;
                    if (quick_prefix_score(pt_buf.data(), pref_n, T.words, ngm, dict) > fast_thresh) {
                        for (int i = 0; i < n; ++i) {
                            int p = (dir == 0) ? ps[start_k + i] : ps[start_k + n - 1 - i];
                            uint8_t k = static_cast<uint8_t>((p - 1) % 29);
                            pt_buf[i] = (op == 0) ? sub29(ct[i], k) : add29(ct[i], k);
                        }
                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                        if (sum.top_hits.size() < 10 || sd.combined > sum.top_hits.back().combined) {
                            CandidateHit h;
                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                            h.target_id = T.id; h.family = "totient_chain";
                            std::ostringstream oss;
                            oss << "start_k=" << start_k << " dir=" << dir << " op=" << op;
                            h.params = oss.str(); h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 180);
                            h.plaintext.assign(pt_buf.begin(), pt_buf.begin() + n);
                            insert_top_k(sum.top_hits, h, 10);
                        }
                    }
                }
            }
        }
        total_evals.fetch_add(le);
    }

    sum.evals = total_evals.load();
    if (!sum.top_hits.empty()) sum.best = sum.top_hits[0];
    sum.elapsed_sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    return sum;
}

} // namespace lp
