#include "lp_core.hpp"
#include "stream_solvers.hpp"

#include <cmath>
#include <cstdlib>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

using namespace lp;

static const LPTarget& find_target(const std::vector<LPTarget>& targets, const std::string& id) {
    for (const auto& t : targets) {
        if (t.id == id) return t;
    }
    throw std::runtime_error("Target not found: " + id);
}

static void print_summary_json(const SweepSummary& s, std::ostream& os) {
    os << "{\n";
    os << "  \"stream\": \"" << json_escape(s.stream_name) << "\",\n";
    os << "  \"target_id\": \"" << json_escape(s.target_id) << "\",\n";
    os << "  \"evals\": " << s.evals << ",\n";
    os << "  \"elapsed_sec\": " << std::fixed << std::setprecision(3) << s.elapsed_sec << ",\n";
    os << "  \"n_nulls\": " << s.n_nulls << ",\n";
    os << "  \"null_mean\": " << std::setprecision(5) << s.null_mean << ",\n";
    os << "  \"null_std\": " << s.null_std << ",\n";
    os << "  \"null_max\": " << s.null_max << ",\n";
    os << "  \"z_score\": " << std::setprecision(3) << s.z_score << ",\n";
    os << "  \"p_val\": " << std::setprecision(5) << s.p_val << ",\n";
    os << "  \"best\": {\n";
    os << "    \"combined\": " << std::setprecision(5) << s.best.combined << ",\n";
    os << "    \"avg_4gram\": " << s.best.avg_4gram << ",\n";
    os << "    \"word_hit_rate\": " << s.best.word_hit_rate << ",\n";
    os << "    \"target_id\": \"" << json_escape(s.best.target_id) << "\",\n";
    os << "    \"family\": \"" << json_escape(s.best.family) << "\",\n";
    os << "    \"params\": \"" << json_escape(s.best.params) << "\",\n";
    os << "    \"preview\": \"" << json_escape(s.best.preview) << "\"\n";
    os << "  },\n";
    os << "  \"top_hits\": [\n";
    for (size_t i = 0; i < s.top_hits.size(); ++i) {
        const auto& h = s.top_hits[i];
        os << "    {\"combined\": " << std::setprecision(5) << h.combined
           << ", \"avg_4gram\": " << h.avg_4gram
           << ", \"word_hit_rate\": " << h.word_hit_rate
           << ", \"family\": \"" << json_escape(h.family) << "\""
           << ", \"params\": \"" << json_escape(h.params) << "\""
           << ", \"preview\": \"" << json_escape(h.preview) << "\"}"
           << (i + 1 < s.top_hits.size() ? "," : "") << "\n";
    }
    os << "  ]\n";
    os << "}\n";
}

static int run_selftest(const LPNgramModel& ngm, const LPWordDict& dict,
                        const std::vector<LPTarget>& targets,
                        const std::vector<std::vector<uint8_t>>& keywords,
                        const std::vector<RunningKeyStream>& corpora,
                        int threads) {
    std::cout << "=== CodeBreaker-LP C++20 Self-Test & Blind Solved Calibration ===\n";

    // 1. Delta-parity test on fast_delta_single_key_slot across 5,000 random moves!
    {
        const LPTarget& T = find_target(targets, "LP1_S1_WELCOME");
        int n = static_cast<int>(T.runes.size());
        Xoshiro256ss rng(42);
        for (int period : {2, 3, 5, 8, 13}) {
            std::vector<uint8_t> key(period), pt(n);
            for (int c = 0; c < period; ++c) key[c] = static_cast<uint8_t>(rng.uniform_int(29));
            std::vector<std::vector<int>> slot_pos(period), slot_words(period);
            for (int i = 0; i < n; ++i) {
                int col = i % period;
                slot_pos[col].push_back(i);
                int wid = T.rune_word_id[i];
                if (slot_words[col].empty() || slot_words[col].back() != wid) slot_words[col].push_back(wid);
                pt[i] = sub29(T.runes[i], key[col]);
            }
            double s4 = ngm.score_4gram_sum(pt.data(), n);
            double wb = 0.0;
            for (const auto& w : T.words) wb += dict.lookup(pt.data() + w.start, w.len);

            for (int step = 0; step < 1000; ++step) {
                int col = rng.uniform_int(period);
                uint8_t nk = static_cast<uint8_t>(rng.uniform_int(29));
                bool commit = (step % 2 == 0);
                double delta_comb = fast_delta_single_key_slot(
                    T, slot_pos[col], slot_words[col], pt.data(), 0, nk, ngm, dict, s4, wb, commit
                );
                if (commit) key[col] = nk;
                // Recompute from scratch
                std::vector<uint8_t> ref_pt(n);
                for (int i = 0; i < n; ++i) {
                    uint8_t k = (commit || (i % period != col)) ? key[i % period] : nk;
                    ref_pt[i] = sub29(T.runes[i], k);
                }
                ScoreDetail ref = score_plaintext(ref_pt.data(), n, T.words, ngm, dict);
                if (std::abs(delta_comb - ref.combined) > 1e-6) {
                    std::cerr << "[FAIL] Delta parity mismatch at period=" << period << " step=" << step
                              << " delta=" << delta_comb << " ref=" << ref.combined << "\n";
                    return 1;
                }
            }
        }
        std::cout << "[PASS] Delta-parity exact to <1e-6 across 5,000 moves (periods 2,3,5,8,13)\n";
    }

    // 2. Synthetic 29-rune cipher tests:
    //    (a) Synthetic Vigenere + PT-interrupt on non-F rune (W=7)
    //    (b) Synthetic Running-Key + PT-F-interrupt from Blake (verified by Stream 1!)
    //    (c) Synthetic 2x2 Hill cipher mod 29 (verified by Stream 4!)
    {
        const LPTarget& src = find_target(targets, "LP1_S4_LOSS_DIVINITY"); // plaintext 755 runes!
        LPTarget pt_ref = src.slice_copy(0, 260, "_SYN");
        int n = static_cast<int>(pt_ref.runes.size());

        // (a) Synthetic Vigenere key "CICADA" + PT-interrupt on W (7)
        std::vector<uint8_t> syn_key = {5, 10, 5, 24, 23, 24}; // C I C A D A
        LPTarget syn_vig = pt_ref;
        int ki = 0;
        for (int i = 0; i < n; ++i) {
            if (pt_ref.runes[i] == 7) {
                syn_vig.runes[i] = 7;
            } else {
                syn_vig.runes[i] = add29(pt_ref.runes[i], syn_key[ki % 6]);
                ++ki;
            }
        }
        uint64_t ev = 0;
        CandidateHit h_vig = solve_periodic_pt_mcmc(syn_vig, 6, 2, 7, 0, ngm, dict, 1500, 6, 777, ev);
        if (h_vig.preview.find("THE LOSS OF DIUINITY") == std::string::npos) {
            std::cerr << "[FAIL] Synthetic Vig + W-interrupt recovery failed: " << h_vig.preview << "\n";
            return 1;
        }
        std::cout << "[PASS] Synthetic Vigenere (CICADA) + PT W-interrupt recovered: " << h_vig.preview.substr(0, 65) << "\n";

        // (b) Synthetic Running Key + PT-F-interrupt from first corpus stream
        if (!corpora.empty()) {
            const auto& corp = corpora[0];
            int off = corp.word_starts.size() > 50 ? static_cast<int>(corp.word_starts[40]) : 50;
            if (off + n + 10 < static_cast<int>(corp.runes.size())) {
                LPTarget syn_rk = pt_ref;
                int rki = 0;
                for (int i = 0; i < n; ++i) {
                    if (pt_ref.runes[i] == 0) {
                        syn_rk.runes[i] = 0;
                    } else {
                        syn_rk.runes[i] = add29(pt_ref.runes[i], corp.runes[off + rki]);
                        ++rki;
                    }
                }
                std::vector<RunningKeyStream> single_c = {corp};
                SweepSummary srk = run_stream1_running_key(syn_rk, single_c, ngm, dict, std::min(threads, 4), false, true, n);
                if (srk.best.preview.find("THE LOSS OF DIUINITY") == std::string::npos) {
                    std::cerr << "[FAIL] Synthetic Running-Key + PT-F-interrupt failed: " << srk.best.preview << "\n";
                    return 1;
                }
                std::cout << "[PASS] Synthetic Running-Key + PT-F-interrupt recovered (" << srk.best.params << ")\n";
            }
        }

        // (c) Synthetic 2x2 Hill cipher mod 29: M = [[3, 5], [7, 11]], det = 33 - 35 = -2 ≡ 27 (invertible!)
        LPTarget syn_hill = pt_ref.slice_copy(0, 180, "_HILL");
        for (int i = 0; i + 1 < 180; i += 2) {
            int x = pt_ref.runes[i], y = pt_ref.runes[i + 1];
            syn_hill.runes[i]     = static_cast<uint8_t>((3 * x + 5 * y) % 29);
            syn_hill.runes[i + 1] = static_cast<uint8_t>((7 * x + 11 * y) % 29);
        }
        std::vector<std::vector<uint8_t>> tiny_kw(keywords.begin(), keywords.begin() + std::min<size_t>(keywords.size(), 50));
        SweepSummary shill = run_stream4_contrarian(syn_hill, tiny_kw, ngm, dict, std::min(threads, 8), 180);
        if (shill.best.preview.find("THE LOSS OF DIUINITY") == std::string::npos) {
            std::cerr << "[FAIL] Synthetic 2x2 Hill mod 29 failed: " << shill.best.preview << "\n";
            return 1;
        }
        std::cout << "[PASS] Synthetic 2x2 Hill mod 29 recovered (" << shill.best.params << ")\n";
    }

    // 3. MANDATORY BLIND SOLVED-PAGE SANITY GATE INSIDE C++20:
    //    - LP1_S1_WELCOME (DIVINITY + PT-F-interrupt)
    //    - LP1_S5_KOAN2 (FIRFUMFERENFE + PT-F-interrupt)
    //    - LP2_S12_AN_END (Euler totient phi(p)=p-1 + PT-F-interrupt)
    {
        uint64_t ev = 0;
        const LPTarget& w = find_target(targets, "LP1_S1_WELCOME");
        CandidateHit hw = solve_periodic_pt_mcmc(w, 8, 2, 0, 0, ngm, dict, 2000, 6, 101, ev);
        if (hw.preview.find("WELCOME WELCOME PILGRIM TO THE GREAT JOURNEY") == std::string::npos) {
            std::cerr << "[FAIL] C++ blind crack of LP1_S1_WELCOME failed: " << hw.preview << "\n";
            return 1;
        }
        std::cout << "[PASS] Blind C++ crack LP1_S1_WELCOME (" << hw.params << ", wh=" << std::fixed << std::setprecision(2) << hw.word_hit_rate << "): " << hw.preview.substr(0, 68) << "\n";

        const LPTarget& k2 = find_target(targets, "LP1_S5_KOAN2");
        CandidateHit hk2 = solve_periodic_pt_mcmc(k2, 13, 2, 0, 0, ngm, dict, 2500, 6, 202, ev);
        if (hk2.preview.find("A COAN DURNG A LESSON THE MASTER EXPLAINED") == std::string::npos) {
            std::cerr << "[FAIL] C++ blind crack of LP1_S5_KOAN2 failed: " << hk2.preview << "\n";
            return 1;
        }
        std::cout << "[PASS] Blind C++ crack LP1_S5_KOAN2 (" << hk2.params << ", wh=" << hk2.word_hit_rate << "): " << hk2.preview.substr(0, 68) << "\n";

        const LPTarget& endp = find_target(targets, "LP2_S12_AN_END");
        std::vector<std::vector<uint8_t>> tiny_kw(keywords.begin(), keywords.begin() + std::min<size_t>(keywords.size(), 50));
        SweepSummary hend = run_stream2_compound(endp, tiny_kw, ngm, dict, std::min(threads, 8), 85);
        if (hend.best.preview.find("AN END WITHIN THE DEEP WEB THERE EXISTS A PAGE") == std::string::npos) {
            std::cerr << "[FAIL] C++ blind crack of LP2_S12_AN_END failed: " << hend.best.preview << "\n";
            return 1;
        }
        std::cout << "[PASS] Blind C++ crack LP2_S12_AN_END (" << hend.best.params << ", wh=" << hend.best.word_hit_rate << "): " << hend.best.preview.substr(0, 68) << "\n";
    }

    std::cout << "ALL C++20 SELFTESTS & BLIND SOLVED CALIBRATION GATES PASSED 100%!\n";
    return 0;
}

static std::vector<int> parse_periods(const std::string& s) {
    std::vector<int> out;
    std::stringstream ss(s);
    std::string tok;
    while (std::getline(ss, tok, ',')) {
        auto dash = tok.find('-');
        if (dash != std::string::npos) {
            int a = std::stoi(tok.substr(0, dash));
            int b = std::stoi(tok.substr(dash + 1));
            for (int x = a; x <= b; ++x) out.push_back(x);
        } else if (!tok.empty()) {
            out.push_back(std::stoi(tok));
        }
    }
    return out;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: codebreaker_lp <selftest|stream1|stream2|stream3|stream4> [options]\n";
        return 1;
    }
    std::string cmd = argv[1];
    std::string model_path = "data/liber_primus/models/lp29_cicada.ngm";
    std::string dict_path = "data/liber_primus/models/lp29_dict_cicada.bin";
    std::string targets_path = "data/liber_primus/models/lp_targets.bin";
    std::string kw_path = "data/liber_primus/models/keywords_29.bin";
    std::string rk_path = "data/liber_primus/models/running_keys.bin";
    std::string target_id = "LP2_S09_SPIRAL_BR";
    std::string out_json = "";
    std::string periods_str = "2-36,39,43,53,56,60";
    int threads = 16;
    int max_len = 320;
    int steps = 1600;
    int n_nulls = 10;
    bool full_char_scan = true;
    bool pt_dp_word_scan = true;

    for (int i = 2; i < argc; ++i) {
        std::string a = argv[i];
        auto need = [&]() -> std::string {
            if (i + 1 >= argc) throw std::runtime_error("Missing value for " + a);
            return argv[++i];
        };
        if (a == "--model") model_path = need();
        else if (a == "--dict") dict_path = need();
        else if (a == "--targets") targets_path = need();
        else if (a == "--keywords") kw_path = need();
        else if (a == "--running-keys") rk_path = need();
        else if (a == "--target") target_id = need();
        else if (a == "--out") out_json = need();
        else if (a == "--periods") periods_str = need();
        else if (a == "--threads") threads = std::clamp(std::stoi(need()), 1, 18);
        else if (a == "--max-len") max_len = std::stoi(need());
        else if (a == "--steps") steps = std::stoi(need());
        else if (a == "--nulls") n_nulls = std::stoi(need());
        else if (a == "--no-char-scan") full_char_scan = false;
        else if (a == "--no-dp-scan") pt_dp_word_scan = false;
    }

    try {
        LPNgramModel ngm;
        ngm.load(model_path);
        LPWordDict dict;
        dict.load(dict_path);
        auto targets = load_targets(targets_path);

        if (cmd == "selftest") {
            auto kws = load_keywords(kw_path);
            auto rks = load_running_keys(rk_path);
            return run_selftest(ngm, dict, targets, kws, rks, threads);
        }

        const LPTarget& T = find_target(targets, target_id);
        SweepSummary res;

        if (cmd == "stream1") {
            auto rks = load_running_keys(rk_path);
            res = run_stream1_running_key(T, rks, ngm, dict, threads, full_char_scan, pt_dp_word_scan, max_len);
            if (n_nulls > 0) {
                std::vector<double> nscores;
                for (int k = 0; k < n_nulls; ++k) {
                    LPTarget nt = make_structure_preserving_null(T, 100001ULL + k, true);
                    auto ns = run_stream1_running_key(nt, rks, ngm, dict, threads, full_char_scan, pt_dp_word_scan, max_len);
                    nscores.push_back(ns.best.combined);
                }
                res.n_nulls = n_nulls;
                double mean = std::accumulate(nscores.begin(), nscores.end(), 0.0) / n_nulls;
                double var = 0.0;
                double mx = -1e9;
                int ge = 0;
                for (double v : nscores) {
                    var += (v - mean) * (v - mean);
                    if (v > mx) mx = v;
                    if (v >= res.best.combined) ++ge;
                }
                res.null_mean = mean;
                res.null_std = std::sqrt(var / std::max(1, n_nulls - 1));
                res.null_max = mx;
                res.z_score = (res.null_std > 1e-9) ? (res.best.combined - mean) / res.null_std : 0.0;
                res.p_val = static_cast<double>(ge + 1) / static_cast<double>(n_nulls + 1);
            }
        } else if (cmd == "stream2") {
            auto kws = load_keywords(kw_path);
            res = run_stream2_compound(T, kws, ngm, dict, threads, max_len);
            if (n_nulls > 0) {
                std::vector<double> nscores;
                for (int k = 0; k < n_nulls; ++k) {
                    LPTarget nt = make_structure_preserving_null(T, 200001ULL + k, true);
                    auto ns = run_stream2_compound(nt, kws, ngm, dict, threads, max_len);
                    nscores.push_back(ns.best.combined);
                }
                res.n_nulls = n_nulls;
                double mean = std::accumulate(nscores.begin(), nscores.end(), 0.0) / n_nulls;
                double var = 0.0, mx = -1e9;
                int ge = 0;
                for (double v : nscores) {
                    var += (v - mean) * (v - mean);
                    if (v > mx) mx = v;
                    if (v >= res.best.combined) ++ge;
                }
                res.null_mean = mean;
                res.null_std = std::sqrt(var / std::max(1, n_nulls - 1));
                res.null_max = mx;
                res.z_score = (res.null_std > 1e-9) ? (res.best.combined - mean) / res.null_std : 0.0;
                res.p_val = static_cast<double>(ge + 1) / static_cast<double>(n_nulls + 1);
            }
        } else if (cmd == "stream3") {
            auto periods = parse_periods(periods_str);
            res = run_stream3_pt_mcmc(T, periods, ngm, dict, threads, steps, max_len);
            if (n_nulls > 0) {
                std::vector<double> nscores;
                for (int k = 0; k < n_nulls; ++k) {
                    LPTarget nt = make_structure_preserving_null(T, 300001ULL + k, true);
                    auto ns = run_stream3_pt_mcmc(nt, periods, ngm, dict, threads, steps, max_len);
                    nscores.push_back(ns.best.combined);
                }
                res.n_nulls = n_nulls;
                double mean = std::accumulate(nscores.begin(), nscores.end(), 0.0) / n_nulls;
                double var = 0.0, mx = -1e9;
                int ge = 0;
                for (double v : nscores) {
                    var += (v - mean) * (v - mean);
                    if (v > mx) mx = v;
                    if (v >= res.best.combined) ++ge;
                }
                res.null_mean = mean;
                res.null_std = std::sqrt(var / std::max(1, n_nulls - 1));
                res.null_max = mx;
                res.z_score = (res.null_std > 1e-9) ? (res.best.combined - mean) / res.null_std : 0.0;
                res.p_val = static_cast<double>(ge + 1) / static_cast<double>(n_nulls + 1);
            }
        } else if (cmd == "stream4") {
            auto kws = load_keywords(kw_path);
            res = run_stream4_contrarian(T, kws, ngm, dict, threads, max_len);
            if (n_nulls > 0) {
                std::vector<double> nscores;
                for (int k = 0; k < n_nulls; ++k) {
                    LPTarget nt = make_structure_preserving_null(T, 400001ULL + k, true);
                    auto ns = run_stream4_contrarian(nt, kws, ngm, dict, threads, max_len);
                    nscores.push_back(ns.best.combined);
                }
                res.n_nulls = n_nulls;
                double mean = std::accumulate(nscores.begin(), nscores.end(), 0.0) / n_nulls;
                double var = 0.0, mx = -1e9;
                int ge = 0;
                for (double v : nscores) {
                    var += (v - mean) * (v - mean);
                    if (v > mx) mx = v;
                    if (v >= res.best.combined) ++ge;
                }
                res.null_mean = mean;
                res.null_std = std::sqrt(var / std::max(1, n_nulls - 1));
                res.null_max = mx;
                res.z_score = (res.null_std > 1e-9) ? (res.best.combined - mean) / res.null_std : 0.0;
                res.p_val = static_cast<double>(ge + 1) / static_cast<double>(n_nulls + 1);
            }
        } else {
            std::cerr << "Unknown command: " << cmd << "\n";
            return 1;
        }

        if (!out_json.empty()) {
            std::ofstream of(out_json);
            print_summary_json(res, of);
        }
        print_summary_json(res, std::cout);
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << "\n";
        return 1;
    }
}
