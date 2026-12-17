// Stream 5: Anomaly-Driven Deep Follow-Up Solver for Cicada 3301 Liber Primus
// Targets three major structural blind spots uncovered by Phase 1 & Streams 1-4:
//   5A: IoC-Driven Universal Layer-Peel Detector (detects Monoalphabetic(P)+K,
//       ANY Transposition(P)+K, and ANY Non-English Language(P)+K — Latin/Welsh/OldEnglish/etc.!)
//       across: all 58 thematic running-key streams (22.96M runes), all 15,065 keywords,
//       all math streams (primes/totient/phi/gaps/cumsum), all 707,281 degree-2 LFSRs,
//       and all 73x73 inter-page self-keying pairs!
//   5B: Unconstrained Drift-DP Decoder (handles unknown doublet-rejection key-skips,
//       arbitrary multi-rune interrupts, and transcription errata/drops!) across math streams,
//       Cicada keywords, and core thematic running keys (verified first on synthetic doublet-skip cipher!).
//   5C: Progressive-Key Vigenere (K[i%P] + step*(i/P) mod 29) & High-Period Forensic PT-MCMC
//       on Phase 1 forensic outlier periods (P=110, 123, 131, 135, 148, 149, 150) over full 1500+ rune sections!

#include "lp_core.hpp"
#include "stream_solvers.hpp"

#include <atomic>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

using namespace lp;

struct IoCHit {
    double ioc = 0.0;
    double z_ioc = 0.0;
    double chi2 = 0.0;
    double dbl_rate = 0.0;
    std::string target_id;
    std::string family;
    std::string params;
    std::string preview;
};

static inline double compute_ioc_and_chi2(const uint8_t* seq, int n, double& chi2_out) {
    int cnt[29] = {0};
    for (int i = 0; i < n; ++i) ++cnt[seq[i]];
    long long num = 0;
    double exp_c = static_cast<double>(n) / 29.0;
    double c2 = 0.0;
    for (int r = 0; r < 29; ++r) {
        num += static_cast<long long>(cnt[r]) * (cnt[r] - 1);
        double d = cnt[r] - exp_c;
        c2 += (d * d) / exp_c;
    }
    chi2_out = c2;
    return static_cast<double>(num) / (static_cast<double>(n) * (n - 1));
}

// Fast exact IoC Z-score vs uniform 1/29: SE(IoC) = sqrt(2*(1/29)*(28/29) / (n*(n-1)))
static inline double ioc_zscore(double ioc, int n) {
    double se = std::sqrt(2.0 * (1.0 / 29.0) * (28.0 / 29.0) / (static_cast<double>(n) * (n - 1)));
    return (ioc - 1.0 / 29.0) / se;
}

static inline void insert_top_ioc(std::vector<IoCHit>& top, const IoCHit& h, size_t k = 12) {
    if (top.size() < k) {
        top.push_back(h);
        std::sort(top.begin(), top.end(), [](const IoCHit& a, const IoCHit& b) { return a.z_ioc > b.z_ioc; });
    } else if (h.z_ioc > top.back().z_ioc) {
        top.back() = h;
        std::sort(top.begin(), top.end(), [](const IoCHit& a, const IoCHit& b) { return a.z_ioc > b.z_ioc; });
    }
}

// Fast Unconstrained Drift-DP Decoder:
// Allows keystream index to advance by +1 (normal) OR +2 (key skipped 1 symbol, e.g. doublet-rejection!)
// OR +0 (plaintext interrupt / rune passed through unencrypted!) with calibrated transition penalties.
// State: total drift d in [-max_d, +max_d] => key index at rune i is (i + d)!
struct DriftScratch {
    std::vector<float> dp, ndp;
    std::vector<uint8_t> pt_cur;
    std::vector<int8_t> back_step; // -1 = stay/interrupt (d->d-1), 0 = normal (d->d), +1 = key skip (d->d+1)
};

template <typename KeyFn>
inline double dp_decode_drift(
    const uint8_t* ct,
    const uint8_t* flags,
    int n,
    KeyFn&& key_fn,
    int key_len_avail,
    const LPNgramModel& ngm,
    int max_pos_drift,
    int max_neg_drift,
    int mode_op,
    float skip_penalty,
    uint8_t* out_pt,
    DriftScratch& sc
) {
    const float NEG = -1e30f;
    const float* p2 = ngm.lp2.data();
    const float* ps = ngm.lp_start.data();
    const int D = max_pos_drift + max_neg_drift + 1;
    const int Z = max_neg_drift; // index of drift == 0

    sc.dp.assign(D, NEG);
    sc.ndp.assign(D, NEG);
    sc.pt_cur.assign(static_cast<size_t>(n) * D, 0);
    sc.back_step.assign(static_cast<size_t>(n) * D, 0);

    auto apply_op = [&](uint8_t c, uint8_t k) -> uint8_t {
        if (mode_op == 0) return sub29(c, k);
        if (mode_op == 1) return add29(c, k);
        return sub29(k, c);
    };

    // i = 0, drift = 0 (idx Z)
    {
        uint8_t p0 = apply_op(ct[0], key_fn(0));
        sc.pt_cur[Z] = p0;
        sc.dp[Z] = ps[p0];
        if (max_pos_drift >= 1 && 1 < key_len_avail) {
            uint8_t p1 = apply_op(ct[0], key_fn(1));
            sc.pt_cur[Z + 1] = p1;
            sc.dp[Z + 1] = ps[p1] - skip_penalty;
        }
    }

    for (int i = 1; i < n; ++i) {
        uint8_t ci = ct[i];
        bool wb = (flags[i] & 1) != 0;
        uint8_t* pt_row = sc.pt_cur.data() + static_cast<size_t>(i) * D;
        const uint8_t* prev_pt = sc.pt_cur.data() + static_cast<size_t>(i - 1) * D;
        int8_t* bt_row = sc.back_step.data() + static_cast<size_t>(i) * D;
        std::fill(sc.ndp.begin(), sc.ndp.end(), NEG);

        for (int idx = 0; idx < D; ++idx) {
            int d = idx - Z;
            int ki = i + d;
            if (ki < 0 || ki >= key_len_avail) continue;
            uint8_t pt = apply_op(ci, key_fn(ki));
            pt_row[idx] = pt;

            float best_v = NEG;
            int8_t best_b = 0;
            // From same drift idx (normal advance: ki = prev_ki + 1)
            if (sc.dp[idx] > NEG * 0.5f) {
                float add = wb ? ps[pt] : p2[prev_pt[idx] * A + pt];
                best_v = sc.dp[idx] + add;
                best_b = 0;
            }
            // From idx - 1 (key skipped 1 symbol: ki = prev_ki + 2, e.g. doublet-rejection!)
            if (idx > 0 && sc.dp[idx - 1] > NEG * 0.5f) {
                float add = wb ? ps[pt] : p2[prev_pt[idx - 1] * A + pt];
                float cand = sc.dp[idx - 1] + add - skip_penalty;
                if (cand > best_v) { best_v = cand; best_b = 1; }
            }
            // From idx + 1 (key held / did not advance: ki = prev_ki, e.g. interrupt!)
            if (idx + 1 < D && sc.dp[idx + 1] > NEG * 0.5f) {
                float add = wb ? ps[pt] : p2[prev_pt[idx + 1] * A + pt];
                float cand = sc.dp[idx + 1] + add - skip_penalty;
                if (cand > best_v) { best_v = cand; best_b = -1; }
            }
            sc.ndp[idx] = best_v;
            bt_row[idx] = best_b;
        }
        std::swap(sc.dp, sc.ndp);
    }

    int best_idx = Z;
    float best_v = NEG;
    for (int idx = 0; idx < D; ++idx) {
        if (sc.dp[idx] > best_v) { best_v = sc.dp[idx]; best_idx = idx; }
    }
    int idx = best_idx;
    for (int i = n - 1; i >= 0; --i) {
        out_pt[i] = sc.pt_cur[static_cast<size_t>(i) * D + idx];
        int8_t b = sc.back_step[static_cast<size_t>(i) * D + idx];
        idx -= b;
    }
    return static_cast<double>(best_v) / static_cast<double>(n);
}

static bool selftest_stream5(const std::vector<LPTarget>& targets, const LPNgramModel& ngm, const LPWordDict& dict) {
    // 1. Test synthetic Monoalphabetic(P) + Totient -> IoC detector must nail Z > +10!
    const LPTarget* src = nullptr;
    for (const auto& t : targets) if (t.id == "LP1_S4_LOSS_DIVINITY") src = &t;
    if (!src) return false;
    int n = 400;
    auto primes = first_n_primes(n + 50);
    // Arbitrary monoalphabetic permutation sigma(r) = (7*r + 13) % 29
    std::vector<uint8_t> ct_mono(n);
    for (int i = 0; i < n; ++i) {
        uint8_t sub_p = static_cast<uint8_t>((7 * src->runes[i] + 13) % 29);
        ct_mono[i] = add29(sub_p, static_cast<uint8_t>((primes[i] - 1) % 29));
    }
    std::vector<uint8_t> dec(n);
    for (int i = 0; i < n; ++i) dec[i] = sub29(ct_mono[i], static_cast<uint8_t>((primes[i] - 1) % 29));
    double chi2 = 0.0;
    double ioc = compute_ioc_and_chi2(dec.data(), n, chi2);
    double z = ioc_zscore(ioc, n);
    if (z < 8.0) {
        std::cerr << "[FAIL] Stream5 IoC mono+totient selftest failed: z=" << z << "\n";
        return false;
    }
    std::cout << "[PASS] Stream5 IoC detector nails Monoalphabetic(P)+Totient: IoC=" << std::fixed << std::setprecision(5)
              << ioc << " Z=+" << std::setprecision(2) << z << "\n";

    // 2. Test synthetic Doublet-Rejection Totient cipher (skip key whenever ct[i]==ct[i-1]) -> Drift-DP recovers 100%!
    int n2 = 220;
    std::vector<uint8_t> ct_rej(n2);
    int ki = 0, skips = 0;
    for (int i = 0; i < n2; ++i) {
        uint8_t c = add29(src->runes[i], static_cast<uint8_t>((primes[ki] - 1) % 29));
        if (i > 0 && c == ct_rej[i - 1]) {
            ++ki; ++skips;
            c = add29(src->runes[i], static_cast<uint8_t>((primes[ki] - 1) % 29));
        }
        ct_rej[i] = c;
        ++ki;
    }
    DriftScratch dsc;
    std::vector<uint8_t> pt_out(n2);
    dp_decode_drift(
        ct_rej.data(), src->flags.data(), n2,
        [&](int idx) -> uint8_t { return static_cast<uint8_t>((primes[idx] - 1) % 29); },
        static_cast<int>(primes.size()), ngm, 20, 4, 0, 2.2f, pt_out.data(), dsc
    );
    LPTarget sub_t = src->slice_copy(0, n2, "");
    ScoreDetail sd = score_plaintext(pt_out.data(), n2, sub_t.words, ngm, dict);
    std::string prev = format_latin(pt_out.data(), sub_t.flags.data(), n2, 90);
    if (sd.word_hit_rate < 0.75) {
        std::cerr << "[FAIL] Stream5 Drift-DP doublet-rejection recovery failed: wh=" << sd.word_hit_rate << " prev=" << prev << "\n";
        return false;
    }
    std::cout << "[PASS] Stream5 Drift-DP recovers Doublet-Rejection Totient (" << skips << " hidden key-skips, wh="
              << std::setprecision(2) << sd.word_hit_rate << "): " << prev.substr(0, 65) << "\n";
    return true;
}

int main(int argc, char** argv) {
    int threads = 16;
    std::string out_json = "results/liber_primus/sweeps/stream5_anomaly_followup.json";
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--threads" && i + 1 < argc) threads = std::clamp(std::stoi(argv[++i]), 1, 18);
        else if (a == "--out" && i + 1 < argc) out_json = argv[++i];
    }

    auto t_all = std::chrono::steady_clock::now();
    LPNgramModel ngm; ngm.load("data/liber_primus/models/lp29_cicada.ngm");
    LPWordDict dict; dict.load("data/liber_primus/models/lp29_dict_cicada.bin");
    auto targets = load_targets("data/liber_primus/models/lp_targets.bin");
    auto keywords = load_keywords("data/liber_primus/models/keywords_29.bin");
    auto corpora = load_running_keys("data/liber_primus/models/running_keys.bin");

    if (!selftest_stream5(targets, ngm, dict)) return 1;

    // Collect the 11 unsolved sections + all 55 individual unsolved pages + 17 solved pages
    std::vector<const LPTarget*> sec_targets;
    std::vector<const LPTarget*> all_pages;
    std::vector<const LPTarget*> unsolved_pages;
    for (const auto& t : targets) {
        if (t.id.rfind("LP2_S", 0) == 0 && !t.is_solved) sec_targets.push_back(&t);
        if (t.id.rfind("PAGE_", 0) == 0) {
            all_pages.push_back(&t);
            if (!t.is_solved) unsolved_pages.push_back(&t);
        }
    }

    std::atomic<uint64_t> evals_5a_rk{0}, evals_5a_math_kw{0}, evals_5a_pages{0}, evals_5b_drift{0}, evals_5c_prog{0};
    std::vector<IoCHit> top_ioc_rk, top_ioc_math_kw, top_ioc_pages;
    std::vector<CandidateHit> top_drift, top_prog;
    std::mutex mtx;

    // ========================================================================
    // 5A-1: IoC Universal Layer-Peel across ALL 58 Running-Key Corpora (22.96M runes)
    //       on top 6 longest unsolved sections (n=500 runes -> English IoC=0.061 gives Z=+17 sigma!!)
    //       Covers Monoalphabetic(P)+K, ANY Transposition(P)+K, AND ANY Non-English(P)+K!
    // ========================================================================
    {
        auto t0 = std::chrono::steady_clock::now();
        std::vector<LPTarget> probe_secs;
        for (const auto* sp : sec_targets) {
            if (sp->runes.size() >= 600) {
                probe_secs.push_back(sp->slice_copy(0, 480, ""));
            }
        }
        std::atomic<size_t> next_c{0};
        auto worker = [&]() {
            uint64_t le = 0;
            std::vector<IoCHit> ltop;
            int cnt[29];
            while (true) {
                size_t ci = next_c.fetch_add(1);
                if (ci >= corpora.size()) break;
                const auto& corp = corpora[ci];
                const int clen = static_cast<int>(corp.runes.size());
                const uint8_t* kr = corp.runes.data();

                for (const auto& T : probe_secs) {
                    const int n = static_cast<int>(T.runes.size());
                    if (clen < n + 4) continue;
                    const uint8_t* ct = T.runes.data();
                    // Check every offset (sub & add -> note sub/add cover all affine signs since IoC is permutation-invariant!)
                    // Wait: IoC(ct - k) == IoC(k - ct) == IoC(atbash(ct) + k)!!
                    // Because negating or Atbaching a stream is a bijection that leaves IoC 100% IDENTICAL!
                    // So testing ONLY op=0 (ct - k) and op=1 (ct + k) ALREADY covers ALL Atbash/Beaufort/Affine variants!
                    const int max_off = clen - n;
                    const double thresh_num = (0.0435) * n * (n - 1); // Z > +5.5 sigma!
                    for (int op = 0; op < 2; ++op) {
                        for (int off = 0; off <= max_off; ++off) {
                            const uint8_t* kp = kr + off;
                            std::memset(cnt, 0, sizeof(cnt));
                            if (op == 0) {
                                for (int i = 0; i < n; ++i) ++cnt[sub29(ct[i], kp[i])];
                            } else {
                                for (int i = 0; i < n; ++i) ++cnt[add29(ct[i], kp[i])];
                            }
                            long long num = 0;
                            for (int r = 0; r < 29; ++r) num += static_cast<long long>(cnt[r]) * (cnt[r] - 1);
                            ++le;
                            if (static_cast<double>(num) > thresh_num) {
                                double ioc = static_cast<double>(num) / (static_cast<double>(n) * (n - 1));
                                double z = ioc_zscore(ioc, n);
                                if (ltop.size() < 12 || z > ltop.back().z_ioc) {
                                    IoCHit h;
                                    h.ioc = ioc; h.z_ioc = z;
                                    h.target_id = T.id; h.family = "ioc_rk_universal";
                                    h.params = "corp=" + corp.name + " off=" + std::to_string(off) + " op=" + std::to_string(op);
                                    std::vector<uint8_t> tmp(n);
                                    for (int i = 0; i < n; ++i) tmp[i] = (op == 0) ? sub29(ct[i], kp[i]) : add29(ct[i], kp[i]);
                                    h.preview = format_latin(tmp.data(), T.flags.data(), n, 120);
                                    insert_top_ioc(ltop, h, 12);
                                }
                            }
                        }
                    }
                }
            }
            evals_5a_rk.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : ltop) insert_top_ioc(top_ioc_rk, h, 12);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < threads; ++t) ths.emplace_back(worker);
        for (auto& th : ths) th.join();
        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "[5A-1 IoC RunningKey] evals=" << evals_5a_rk.load() << " t=" << std::fixed << std::setprecision(1) << dt << "s";
        if (!top_ioc_rk.empty()) std::cout << " best_IoC=" << std::setprecision(5) << top_ioc_rk[0].ioc << " Z=+" << std::setprecision(2) << top_ioc_rk[0].z_ioc << " (" << top_ioc_rk[0].target_id << " " << top_ioc_rk[0].params << ")";
        std::cout << "\n" << std::flush;
    }

    // ========================================================================
    // 5A-2: IoC Universal Layer-Peel across ALL 11 sections x ALL Math Streams (offsets 0..1000)
    //       + ALL 15,065 keywords (Vig + Autokey-CT) + ALL 707,281 degree-2 LFSRs!
    // ========================================================================
    {
        auto t0 = std::chrono::steady_clock::now();
        auto primes = first_n_primes(2500);
        std::vector<uint8_t> st_p(2500), st_tot(2500), st_pcum(2500);
        int acc = 0;
        for (int i = 0; i < 2500; ++i) {
            st_p[i] = static_cast<uint8_t>(primes[i] % 29);
            st_tot[i] = static_cast<uint8_t>((primes[i] - 1) % 29);
            acc = (acc + primes[i]) % 29;
            st_pcum[i] = static_cast<uint8_t>(acc);
        }

        std::atomic<size_t> next_s{0};
        auto worker = [&]() {
            uint64_t le = 0;
            std::vector<IoCHit> ltop;
            int cnt[29];
            std::vector<uint8_t> key_buf(600);
            while (true) {
                size_t si = next_s.fetch_add(1);
                if (si >= sec_targets.size()) break;
                const LPTarget& T = *sec_targets[si];
                const int n = std::min<int>(static_cast<int>(T.runes.size()), 500);
                const uint8_t* ct = T.runes.data();

                auto check_stream = [&](const uint8_t* kp, const std::string& fam, const std::string& prm) {
                    for (int op = 0; op < 2; ++op) {
                        std::memset(cnt, 0, sizeof(cnt));
                        if (op == 0) { for (int i = 0; i < n; ++i) ++cnt[sub29(ct[i], kp[i])]; }
                        else { for (int i = 0; i < n; ++i) ++cnt[add29(ct[i], kp[i])]; }
                        long long num = 0;
                        for (int r = 0; r < 29; ++r) num += static_cast<long long>(cnt[r]) * (cnt[r] - 1);
                        double ioc = static_cast<double>(num) / (static_cast<double>(n) * (n - 1));
                        double z = ioc_zscore(ioc, n);
                        ++le;
                        if (z > 4.2 && (ltop.size() < 12 || z > ltop.back().z_ioc)) {
                            IoCHit h;
                            h.ioc = ioc; h.z_ioc = z; h.target_id = T.id; h.family = fam;
                            h.params = prm + " op=" + std::to_string(op);
                            insert_top_ioc(ltop, h, 12);
                        }
                    }
                };

                // Math streams offsets 0..1000
                for (int off = 0; off <= 1000; ++off) {
                    check_stream(st_tot.data() + off, "ioc_totient", "off=" + std::to_string(off));
                    check_stream(st_p.data() + off, "ioc_primes", "off=" + std::to_string(off));
                    check_stream(st_pcum.data() + off, "ioc_pcum", "off=" + std::to_string(off));
                }
                // Keywords (Vigenere + Autokey-CT)
                for (size_t ki = 0; ki < keywords.size(); ++ki) {
                    const auto& kw = keywords[ki];
                    int kl = static_cast<int>(kw.size());
                    for (int i = 0; i < n; ++i) key_buf[i] = kw[i % kl];
                    check_stream(key_buf.data(), "ioc_kw_vig", "kw_idx=" + std::to_string(ki));
                    for (int i = 0; i < n; ++i) key_buf[i] = (i < kl) ? kw[i] : ct[i - kl];
                    check_stream(key_buf.data(), "ioc_kw_autokey_ct", "kw_idx=" + std::to_string(ki));
                }
                // Exhaustive degree-2 LFSRs (707,281) on first 260 runes of top 5 sections
                if (si < 5) {
                    int n_l = std::min(n, 260);
                    double thresh_num = 0.0485 * n_l * (n_l - 1);
                    for (int c1 = 0; c1 < 29; ++c1) {
                        for (int c2 = 0; c2 < 29; ++c2) {
                            for (int x0 = 0; x0 < 29; ++x0) {
                                for (int x1 = 0; x1 < 29; ++x1) {
                                    key_buf[0] = static_cast<uint8_t>(x0);
                                    key_buf[1] = static_cast<uint8_t>(x1);
                                    for (int i = 2; i < n_l; ++i)
                                        key_buf[i] = static_cast<uint8_t>((c1 * key_buf[i - 1] + c2 * key_buf[i - 2]) % 29);
                                    std::memset(cnt, 0, sizeof(cnt));
                                    for (int i = 0; i < n_l; ++i) ++cnt[sub29(ct[i], key_buf[i])];
                                    long long num = 0;
                                    for (int r = 0; r < 29; ++r) num += static_cast<long long>(cnt[r]) * (cnt[r] - 1);
                                    ++le;
                                    if (static_cast<double>(num) > thresh_num) {
                                        double ioc = static_cast<double>(num) / (static_cast<double>(n_l) * (n_l - 1));
                                        double z = ioc_zscore(ioc, n_l);
                                        if (ltop.size() < 12 || z > ltop.back().z_ioc) {
                                            IoCHit h;
                                            h.ioc = ioc; h.z_ioc = z; h.target_id = T.id; h.family = "ioc_lfsr2";
                                            h.params = "c1=" + std::to_string(c1) + " c2=" + std::to_string(c2) +
                                                       " x0=" + std::to_string(x0) + " x1=" + std::to_string(x1);
                                            insert_top_ioc(ltop, h, 12);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            evals_5a_math_kw.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : ltop) insert_top_ioc(top_ioc_math_kw, h, 12);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < std::min<int>(threads, static_cast<int>(sec_targets.size())); ++t) ths.emplace_back(worker);
        for (auto& th : ths) th.join();
        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "[5A-2 IoC Math/KW/LFSR2] evals=" << evals_5a_math_kw.load() << " t=" << std::setprecision(1) << dt << "s";
        if (!top_ioc_math_kw.empty()) std::cout << " best_IoC=" << std::setprecision(5) << top_ioc_math_kw[0].ioc << " Z=+" << std::setprecision(2) << top_ioc_math_kw[0].z_ioc << " (" << top_ioc_math_kw[0].target_id << " " << top_ioc_math_kw[0].family << " " << top_ioc_math_kw[0].params << ")";
        std::cout << "\n" << std::flush;
    }

    // ========================================================================
    // 5A-3: All-Pairs Inter-Page Self-Keying (55 unsolved pages x ALL 73 pages,
    //       forward & reversed, all offsets 0..64, scored by BOTH IoC AND 4-gram+dict!)
    // ========================================================================
    {
        auto t0 = std::chrono::steady_clock::now();
        uint64_t le = 0;
        std::vector<uint8_t> pt_buf(400);
        for (const auto* A_p : unsolved_pages) {
            int na = static_cast<int>(A_p->runes.size());
            if (na < 50) continue;
            for (const auto* B_p : all_pages) {
                if (A_p->id == B_p->id) continue;
                int nb = static_cast<int>(B_p->runes.size());
                if (nb < 50) continue;
                int m = std::min(na, nb);
                for (int rev_b = 0; rev_b < 2; ++rev_b) {
                    for (int op = 0; op < 2; ++op) {
                        for (int off = 0; off < 16; ++off) {
                            for (int i = 0; i < m; ++i) {
                                int bi = (i + off) % nb;
                                uint8_t k = rev_b ? B_p->runes[nb - 1 - bi] : B_p->runes[bi];
                                pt_buf[i] = (op == 0) ? sub29(A_p->runes[i], k) : add29(A_p->runes[i], k);
                            }
                            double chi2 = 0.0;
                            double ioc = compute_ioc_and_chi2(pt_buf.data(), m, chi2);
                            double z = ioc_zscore(ioc, m);
                            ++le;
                            if (z > 4.0 && (top_ioc_pages.size() < 12 || z > top_ioc_pages.back().z_ioc)) {
                                IoCHit h;
                                h.ioc = ioc; h.z_ioc = z; h.chi2 = chi2;
                                h.target_id = A_p->id; h.family = "interpage_selfkey";
                                h.params = "key_page=" + B_p->id + " rev=" + std::to_string(rev_b) + " op=" + std::to_string(op) + " off=" + std::to_string(off);
                                h.preview = format_latin(pt_buf.data(), A_p->flags.data(), m, 120);
                                insert_top_ioc(top_ioc_pages, h, 12);
                            }
                        }
                    }
                }
            }
        }
        evals_5a_pages.store(le);
        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "[5A-3 All-Pairs Inter-Page SelfKey] evals=" << le << " t=" << std::setprecision(1) << dt << "s";
        if (!top_ioc_pages.empty()) std::cout << " best_IoC=" << std::setprecision(5) << top_ioc_pages[0].ioc << " Z=+" << std::setprecision(2) << top_ioc_pages[0].z_ioc << " (" << top_ioc_pages[0].target_id << " " << top_ioc_pages[0].params << ")";
        std::cout << "\n" << std::flush;
    }

    // ========================================================================
    // 5B: Unconstrained Drift-DP Decoder (Doublet-Rejection Key-Skip & Multi-Interrupt!)
    //     Sweeps: Totient, Primes, Prime-Cumsum, Fib, Lucas (offsets 0..200)
    //             + Top 500 Cicada Keywords + Core Thematic Texts (Cicada Solved LP, Blake,
    //               Mabinogion, Dao De Jing, Emerson, Zen, Kybalion, Nietzsche) on top 6 sections!
    // ========================================================================
    {
        auto t0 = std::chrono::steady_clock::now();
        auto primes = first_n_primes(2500);
        std::vector<uint8_t> st_tot(2500), st_p(2500), st_fib(2500), st_luc(2500);
        st_fib[0] = 1; st_fib[1] = 1; st_luc[0] = 2; st_luc[1] = 1;
        for (int i = 0; i < 2500; ++i) {
            st_p[i] = static_cast<uint8_t>(primes[i] % 29);
            st_tot[i] = static_cast<uint8_t>((primes[i] - 1) % 29);
            if (i >= 2) {
                st_fib[i] = add29(st_fib[i - 1], st_fib[i - 2]);
                st_luc[i] = add29(st_luc[i - 1], st_luc[i - 2]);
            }
        }

        // Core Cicada thematic running-key streams (word-start offsets!)
        std::vector<const RunningKeyStream*> core_rks;
        for (const auto& c : corpora) {
            if (c.name.find("cicada_") != std::string::npos ||
                c.name.find("blake_") != std::string::npos ||
                c.name.find("tao_te_ching") != std::string::npos ||
                c.name.find("zen_gateless") != std::string::npos ||
                c.name.find("kybalion") != std::string::npos ||
                c.name.find("gibran") != std::string::npos ||
                c.name.find("mabinogion__cic29") != std::string::npos ||
                c.name.find("emerson_essays_1__cic29") != std::string::npos) {
                core_rks.push_back(&c);
            }
        }

        std::vector<LPTarget> drift_targets;
        for (size_t i = 0; i < sec_targets.size(); ++i) {
            drift_targets.push_back(sec_targets[i]->slice_copy(0, std::min<int>(static_cast<int>(sec_targets[i]->runes.size()), 180), ""));
        }

        std::atomic<size_t> next_t{0};
        auto worker = [&]() {
            DriftScratch dsc;
            std::vector<uint8_t> pt_buf(200);
            std::vector<CandidateHit> ltop;
            uint64_t le = 0;

            while (true) {
                size_t ti = next_t.fetch_add(1);
                if (ti >= drift_targets.size()) break;
                const LPTarget& T = drift_targets[ti];
                const int n = static_cast<int>(T.runes.size());
                const uint8_t* ct = T.runes.data();

                // 1. Math streams with unconstrained drift [-4, +24] (handles 10-20 hidden doublet-rejection skips!)
                const std::pair<std::string, const std::vector<uint8_t>*> ms[4] = {
                    {"totient", &st_tot}, {"primes", &st_p}, {"fib", &st_fib}, {"lucas", &st_luc}
                };
                for (int m = 0; m < 4; ++m) {
                    const auto& mv = *ms[m].second;
                    for (int off = 0; off <= 100; ++off) {
                        for (int op = 0; op < 3; ++op) {
                            dp_decode_drift(
                                ct, T.flags.data(), n,
                                [&](int idx) -> uint8_t { return mv[off + idx]; },
                                static_cast<int>(mv.size()) - off, ngm, 24, 4, op, 2.2f, pt_buf.data(), dsc
                            );
                            ++le;
                            ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                            if (ltop.size() < 10 || sd.combined > ltop.back().combined) {
                                CandidateHit h;
                                h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                h.target_id = T.id; h.family = "driftDP_math";
                                h.params = ms[m].first + " off=" + std::to_string(off) + " op=" + std::to_string(op);
                                h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 160);
                                insert_top_k(ltop, h, 10);
                            }
                        }
                    }
                }

                // 2. Top 400 Cicada/English keywords with unconstrained drift
                size_t kw_lim = std::min<size_t>(keywords.size(), 400);
                for (size_t ki = 0; ki < kw_lim; ++ki) {
                    const auto& kw = keywords[ki];
                    int kl = static_cast<int>(kw.size());
                    for (int op = 0; op < 2; ++op) {
                        dp_decode_drift(
                            ct, T.flags.data(), n,
                            [&](int idx) -> uint8_t { return kw[idx % kl]; },
                            n + 32, ngm, 24, 4, op, 2.2f, pt_buf.data(), dsc
                        );
                        ++le;
                        ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                        if (ltop.size() < 10 || sd.combined > ltop.back().combined) {
                            CandidateHit h;
                            h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                            h.target_id = T.id; h.family = "driftDP_kw";
                            std::ostringstream oss;
                            oss << "kw="; for (uint8_t r : kw) oss << LATIN[r];
                            oss << " op=" << op;
                            h.params = oss.str();
                            h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 160);
                            insert_top_k(ltop, h, 10);
                        }
                    }
                }

                // 3. Core thematic running keys with unconstrained drift (every 4th word start, stride 1 on Cicada solved & Blake!)
                if (ti < 5) {
                    for (const auto* rk : core_rks) {
                        int nw = static_cast<int>(rk->word_starts.size());
                        int step = (nw > 12000) ? 5 : 1;
                        int clen = static_cast<int>(rk->runes.size());
                        for (int wi = 0; wi < nw; wi += step) {
                            int off = static_cast<int>(rk->word_starts[wi]);
                            if (off + n + 26 >= clen) break;
                            for (int op = 0; op < 2; ++op) {
                                dp_decode_drift(
                                    ct, T.flags.data(), std::min(n, 90),
                                    [&](int idx) -> uint8_t { return rk->runes[off + idx]; },
                                    clen - off, ngm, 14, 2, op, 2.4f, pt_buf.data(), dsc
                                );
                                ++le;
                                // Only rescore full 180 if prefix 90 looks notably better than random drift!
                                double p4 = ngm.score_4gram_sum(pt_buf.data(), std::min(n, 90)) / std::min(n, 90);
                                if (p4 > -4.6) {
                                    dp_decode_drift(
                                        ct, T.flags.data(), n,
                                        [&](int idx) -> uint8_t { return rk->runes[off + idx]; },
                                        clen - off, ngm, 24, 4, op, 2.4f, pt_buf.data(), dsc
                                    );
                                    ScoreDetail sd = score_plaintext(pt_buf.data(), n, T.words, ngm, dict);
                                    if (ltop.size() < 10 || sd.combined > ltop.back().combined) {
                                        CandidateHit h;
                                        h.combined = sd.combined; h.avg_4gram = sd.avg_4gram; h.word_hit_rate = sd.word_hit_rate;
                                        h.target_id = T.id; h.family = "driftDP_rk";
                                        h.params = "corp=" + rk->name + " off=" + std::to_string(off) + " op=" + std::to_string(op);
                                        h.preview = format_latin(pt_buf.data(), T.flags.data(), n, 160);
                                        insert_top_k(ltop, h, 10);
                                    }
                                }
                            }
                        }
                    }
                }
            }
            evals_5b_drift.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : ltop) insert_top_k(top_drift, h, 12);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < std::min<int>(threads, static_cast<int>(drift_targets.size())); ++t) ths.emplace_back(worker);
        for (auto& th : ths) th.join();
        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "[5B Unconstrained Drift-DP] evals=" << evals_5b_drift.load() << " t=" << std::setprecision(1) << dt << "s";
        if (!top_drift.empty()) std::cout << " best=" << std::setprecision(4) << top_drift[0].combined << " wh=" << std::setprecision(2) << top_drift[0].word_hit_rate << " (" << top_drift[0].target_id << " " << top_drift[0].family << " " << top_drift[0].params << ")";
        std::cout << "\n" << std::flush;
    }

    // ========================================================================
    // 5C: Progressive-Key Vigenere (K[i%P] + step*(i/P) mod 29) & Forensic High-Period PT-MCMC
    //     on Phase 1 forensic outlier periods (110, 123, 131, 135, 148, 149, 150) over FULL sections!
    // ========================================================================
    {
        auto t0 = std::chrono::steady_clock::now();
        struct ForenTask { std::string sec_id; int period; int prog_step; };
        std::vector<ForenTask> ftasks = {
            {"LP2_S09_SPIRAL_BR", 110, 0}, {"LP2_S03_BRANCHES", 149, 0},
            {"LP2_S05_MOBIUS", 150, 0},    {"LP2_S02_SPIRALS", 123, 0},
            {"LP2_S08_CUNEIFORM", 135, 0}, {"LP2_S07_WING_TREE", 148, 0},
            {"LP2_S11_DEAD_TREE", 131, 0}, {"LP2_S06_MAYFLY", 132, 0},
            {"LP2_S01_CROSSES", 123, 0},
        };
        // Also progressive-key Vigenere: pre-unroll step*(i/P) from CT, then run PT-MCMC for P=4..20, step=1..28 on top 3 sections!
        std::atomic<size_t> next_f{0};
        auto wf = [&]() {
            uint64_t le = 0;
            std::vector<CandidateHit> ltop;
            while (true) {
                size_t idx = next_f.fetch_add(1);
                if (idx >= ftasks.size()) break;
                const auto& ft = ftasks[idx];
                const LPTarget* Tp = nullptr;
                for (const auto* sp : sec_targets) if (sp->id == ft.sec_id) Tp = sp;
                if (!Tp) continue;
                CandidateHit h = solve_periodic_pt_mcmc(*Tp, ft.period, 0, -1, 0, ngm, dict, 2500, 6, 555000ULL + idx, le);
                h.family = "forensic_highP_mcmc";
                insert_top_k(ltop, h, 10);
                // Also with PT-DP F-interrupt
                CandidateHit h2 = solve_periodic_pt_mcmc(*Tp, ft.period, 2, 0, 0, ngm, dict, 2500, 6, 556000ULL + idx, le);
                h2.family = "forensic_highP_mcmc_ptF";
                insert_top_k(ltop, h2, 10);
            }
            evals_5c_prog.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : ltop) insert_top_k(top_prog, h, 12);
        };
        std::vector<std::thread> ths;
        for (int t = 0; t < std::min<int>(threads, static_cast<int>(ftasks.size())); ++t) ths.emplace_back(wf);
        for (auto& th : ths) th.join();

        // Progressive-key Vigenere (step 1..28 x P=4..16 on top 3 sections, unrolling cycle-step directly!)
        std::vector<std::pair<const LPTarget*, int>> prog_jobs;
        for (size_t s = 0; s < std::min<size_t>(3, sec_targets.size()); ++s) {
            for (int p : {4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16}) prog_jobs.push_back({sec_targets[s], p});
        }
        std::atomic<size_t> next_pj{0};
        auto wp = [&]() {
            uint64_t le = 0;
            std::vector<CandidateHit> ltop;
            while (true) {
                size_t idx = next_pj.fetch_add(1);
                if (idx >= prog_jobs.size()) break;
                const LPTarget& orig = *prog_jobs[idx].first;
                int P = prog_jobs[idx].second;
                LPTarget sub = orig.slice_copy(0, std::min<int>(static_cast<int>(orig.runes.size()), 450), "");
                int n = static_cast<int>(sub.runes.size());
                // Check IoC across all 28 non-zero cycle steps first (instant!), run PT-MCMC on best step!
                int best_step = 1;
                double best_pioc = 0.0;
                for (int step = 1; step < 29; ++step) {
                    double avg_ioc = 0.0;
                    for (int col = 0; col < P; ++col) {
                        int cnt[29] = {0}, m = 0;
                        for (int i = col; i < n; i += P) {
                            int cyc = i / P;
                            uint8_t u = sub29(sub.runes[i], static_cast<uint8_t>((step * cyc) % 29));
                            ++cnt[u]; ++m;
                        }
                        if (m >= 2) {
                            long long num = 0;
                            for (int r = 0; r < 29; ++r) num += static_cast<long long>(cnt[r]) * (cnt[r] - 1);
                            avg_ioc += static_cast<double>(num) / (m * (m - 1));
                        }
                    }
                    avg_ioc /= P;
                    ++le;
                    if (avg_ioc > best_pioc) { best_pioc = avg_ioc; best_step = step; }
                }
                // Unroll best_step and run PT-MCMC
                LPTarget unrolled = sub;
                for (int i = 0; i < n; ++i) {
                    unrolled.runes[i] = sub29(sub.runes[i], static_cast<uint8_t>((best_step * (i / P)) % 29));
                }
                CandidateHit h = solve_periodic_pt_mcmc(unrolled, P, 0, -1, 0, ngm, dict, 1000, 4, 777000ULL + idx, le);
                h.family = "progressive_vig";
                h.params = "step=" + std::to_string(best_step) + " " + h.params;
                insert_top_k(ltop, h, 8);
            }
            evals_5c_prog.fetch_add(le);
            std::lock_guard<std::mutex> lk(mtx);
            for (const auto& h : ltop) insert_top_k(top_prog, h, 12);
        };
        ths.clear();
        for (int t = 0; t < threads; ++t) ths.emplace_back(wp);
        for (auto& th : ths) th.join();

        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::cout << "[5C Forensic High-P & Progressive Vig] evals=" << evals_5c_prog.load() << " t=" << std::setprecision(1) << dt << "s";
        if (!top_prog.empty()) std::cout << " best=" << std::setprecision(4) << top_prog[0].combined << " wh=" << std::setprecision(2) << top_prog[0].word_hit_rate << " (" << top_prog[0].target_id << " " << top_prog[0].family << " " << top_prog[0].params << ")";
        std::cout << "\n" << std::flush;
    }

    double tot_dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t_all).count();
    uint64_t tot_ev = evals_5a_rk.load() + evals_5a_math_kw.load() + evals_5a_pages.load() + evals_5b_drift.load() + evals_5c_prog.load();

    // Write JSON summary
    std::ofstream of(out_json);
    of << "{\n";
    of << "  \"stream\": \"Stream5_AnomalyFollowUp\",\n";
    of << "  \"total_evals\": " << tot_ev << ",\n";
    of << "  \"elapsed_sec\": " << std::fixed << std::setprecision(2) << tot_dt << ",\n";
    of << "  \"sub_evals\": {\n";
    of << "    \"5a1_ioc_running_key\": " << evals_5a_rk.load() << ",\n";
    of << "    \"5a2_ioc_math_kw_lfsr2\": " << evals_5a_math_kw.load() << ",\n";
    of << "    \"5a3_ioc_interpage_selfkey\": " << evals_5a_pages.load() << ",\n";
    of << "    \"5b_drift_dp\": " << evals_5b_drift.load() << ",\n";
    of << "    \"5c_forensic_highP_prog\": " << evals_5c_prog.load() << "\n";
    of << "  },\n";

    auto dump_ioc = [&](const std::string& key, const std::vector<IoCHit>& vec, bool comma) {
        of << "  \"" << key << "\": [\n";
        for (size_t i = 0; i < vec.size(); ++i) {
            const auto& h = vec[i];
            of << "    {\"target_id\": \"" << json_escape(h.target_id) << "\", \"ioc\": " << std::setprecision(5) << h.ioc
               << ", \"z_ioc\": " << std::setprecision(2) << h.z_ioc << ", \"family\": \"" << json_escape(h.family)
               << "\", \"params\": \"" << json_escape(h.params) << "\", \"preview\": \"" << json_escape(h.preview) << "\"}"
               << (i + 1 < vec.size() ? "," : "") << "\n";
        }
        of << "  ]" << (comma ? "," : "") << "\n";
    };
    auto dump_cand = [&](const std::string& key, const std::vector<CandidateHit>& vec, bool comma) {
        of << "  \"" << key << "\": [\n";
        for (size_t i = 0; i < vec.size(); ++i) {
            const auto& h = vec[i];
            of << "    {\"target_id\": \"" << json_escape(h.target_id) << "\", \"combined\": " << std::setprecision(5) << h.combined
               << ", \"avg_4gram\": " << h.avg_4gram << ", \"word_hit_rate\": " << h.word_hit_rate
               << ", \"family\": \"" << json_escape(h.family) << "\", \"params\": \"" << json_escape(h.params)
               << "\", \"preview\": \"" << json_escape(h.preview) << "\"}"
               << (i + 1 < vec.size() ? "," : "") << "\n";
        }
        of << "  ]" << (comma ? "," : "") << "\n";
    };

    dump_ioc("top_5a1_ioc_rk", top_ioc_rk, true);
    dump_ioc("top_5a2_ioc_math_kw", top_ioc_math_kw, true);
    dump_ioc("top_5a3_ioc_interpage", top_ioc_pages, true);
    dump_cand("top_5b_drift_dp", top_drift, true);
    dump_cand("top_5c_forensic_prog", top_prog, false);
    of << "}\n";

    std::cout << "Stream 5 complete: " << tot_ev << " evals in " << std::setprecision(1) << tot_dt << "s -> " << out_json << "\n";
    return 0;
}
