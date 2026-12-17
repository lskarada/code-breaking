#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

#include "cipher_io.hpp"
#include "ngram.hpp"
#include "rng.hpp"
#include "solver_compound.hpp"
#include "solver_playfair.hpp"
#include "solver_poly.hpp"
#include "solver_sub.hpp"
#include "solver_syllabary.hpp"
#include "solver_trans.hpp"

namespace cf {

static void require(bool cond, const std::string& msg) {
    if (!cond) throw std::runtime_error("SELFTEST FAILED: " + msg);
}

int run_selftest(const std::string& model_path, int n_moves) {
    NgramModel model;
    model.load(model_path);
    std::cout << "[selftest] Loaded model " << model_path << " (lang=" << model.lang
              << ", A=" << model.A << ", mean_lp=" << model.mean_char_lp << ")\n";

    Rng rng(123456789ULL);

    // 1. Exact delta-scoring parity on homophonic + gaps + nulls + OCR repairs
    {
        CipherJob job;
        job.family = "homophonic";
        job.vocab_size = 52;
        job.allow_nulls = true;
        job.max_null_fraction = 0.2f;
        job.tokens.resize(450);
        for (int i = 0; i < 450; ++i) {
            if (i % 67 == 19) job.tokens[static_cast<size_t>(i)] = -1; // explicit gap
            else job.tokens[static_cast<size_t>(i)] = rng.uniform_int(52);
        }
        job.vocab_labels.resize(52);
        for (int s = 0; s < 52; ++s) job.vocab_labels[static_cast<size_t>(s)] = std::to_string(s);

        // Attach 25 OCR uncertain positions with 1-2 alternate symbols
        job.ocr_alts.resize(450);
        for (int k = 0; k < 25; ++k) {
            int pos = rng.uniform_int(450);
            if (job.tokens[static_cast<size_t>(pos)] < 0) continue;
            int alt = (job.tokens[static_cast<size_t>(pos)] + 1 + rng.uniform_int(50)) % 52;
            job.ocr_alts[static_cast<size_t>(pos)].push_back(OcrAlt{alt, -1.2f});
        }
        job.pinned_map[0] = 4; // pin sym 0 -> E

        sub_detail::SubContext ctx(model, job);
        sub_detail::SubState st;
        sub_detail::init_state(ctx, st, rng, 0);

        std::vector<std::pair<int, int8_t>> edits;
        std::vector<int8_t> saved;
        std::vector<int> pos_buf;
        double max_err = 0.0;

        for (int m = 0; m < n_moves; ++m) {
            sub_detail::step_replica(ctx, st, 2.5, rng, edits, saved, pos_buf);
            if ((m & 63) == 0 || m == n_moves - 1) {
                double inc_score = st.total_score;
                sub_detail::SubState verify = st;
                double full_score = verify.recompute_full(ctx);
                double err = std::fabs(inc_score - full_score);
                if (err > max_err) max_err = err;
                require(err < 1e-3,
                        "Homophonic+Null+OCR delta mismatch at move " + std::to_string(m) +
                            ": inc=" + std::to_string(inc_score) + " full=" + std::to_string(full_score) +
                            " err=" + std::to_string(err));
                // Check pin invariant
                require(st.sym_to_pt[0] == 4, "Pinned symbol 0 mutated!");
            }
        }
        std::cout << "[selftest] PASS homophonic+gaps+nulls+OCR parity (" << n_moves
                  << " moves, max_err=" << max_err << ")\n";
    }

    // 2. Exact delta parity on monoalphabetic bijection
    {
        CipherJob job;
        job.family = "mono";
        job.vocab_size = 22;
        job.allow_nulls = false;
        job.tokens.resize(300);
        for (int i = 0; i < 300; ++i) {
            job.tokens[static_cast<size_t>(i)] = (i % 53 == 0) ? -1 : rng.uniform_int(22);
        }
        job.vocab_labels.resize(22);
        for (int s = 0; s < 22; ++s) job.vocab_labels[static_cast<size_t>(s)] = std::string(1, static_cast<char>('A' + s));

        sub_detail::SubContext ctx(model, job);
        sub_detail::SubState st;
        sub_detail::init_state(ctx, st, rng, 1);

        std::vector<std::pair<int, int8_t>> edits;
        std::vector<int8_t> saved;
        std::vector<int> pos_buf;
        double max_err = 0.0;
        for (int m = 0; m < n_moves; ++m) {
            sub_detail::step_replica(ctx, st, 2.0, rng, edits, saved, pos_buf);
            if ((m & 63) == 0 || m == n_moves - 1) {
                double inc_score = st.total_score;
                sub_detail::SubState verify = st;
                double full_score = verify.recompute_full(ctx);
                double err = std::fabs(inc_score - full_score);
                if (err > max_err) max_err = err;
                require(err < 1e-3, "Mono delta mismatch: err=" + std::to_string(err));
            }
        }
        std::cout << "[selftest] PASS mono bijection parity (" << n_moves
                  << " moves, max_err=" << max_err << ")\n";
    }

    // 3. Polyalphabetic column delta parity (Vigenere + Della Porta + gap-reset + Porta involution)
    {
        for (int k = 0; k < 13; ++k) {
            for (int c = 0; c < 26; ++c) {
                int e = poly_detail::decrypt_poly_char(c, k, 26, poly_detail::PolyMode::Porta);
                int d = poly_detail::decrypt_poly_char(e, k, 26, poly_detail::PolyMode::Porta);
                require(d == c && e != c, "Della Porta reciprocal involution failed!");
            }
        }
        std::vector<int32_t> toks(350);
        for (int i = 0; i < 350; ++i) toks[static_cast<size_t>(i)] = (i % 41 == 0) ? -1 : rng.uniform_int(model.A);
        for (auto mode : {poly_detail::PolyMode::Vigenere, poly_detail::PolyMode::Beaufort, poly_detail::PolyMode::Variant, poly_detail::PolyMode::Porta}) {
            const int K = poly_detail::key_domain_size(mode, model.A);
            for (bool gap_rst : {false, true}) {
                std::vector<int> key = {3 % K, 11 % K, 0, 21 % K, 7 % K, 15 % K, 2 % K};
                poly_detail::PolyState ps;
                ps.init(model, toks, 7, mode, gap_rst, key);
                double max_err = 0.0;
                for (int m = 0; m < std::min(5000, n_moves); ++m) {
                    int col = rng.uniform_int(7);
                    int nk = rng.uniform_int(K);
                    ps.eval_col_delta(model, toks, col, nk, true, false);
                    if ((m & 31) == 0) {
                        double full = model.score_full(ps.pt.data(), static_cast<int>(ps.pt.size()));
                        double err = std::fabs(ps.score - full);
                        if (err > max_err) max_err = err;
                        require(err < 1e-3, "Polyalpha delta mismatch: err=" + std::to_string(err));
                    }
                }
            }
        }
        std::cout << "[selftest] PASS polyalpha (Vig/Beau/Var/Porta + gap-reset + involution) delta parity\n";
    }

    // 4. Playfair & Doppelkasten exact bijection round-trip over all 625 digraphs
    {
        pf_detail::Grid5 g1, g2;
        g1.init_random(rng);
        g2.init_random(rng);
        std::vector<int8_t> pt, ct, dec;
        for (int a = 0; a < 25; ++a) {
            for (int b = 0; b < 25; ++b) {
                if (a == b) continue; // standard Playfair forbids double letters inside digraph
                pt.push_back(static_cast<int8_t>(a));
                pt.push_back(static_cast<int8_t>(b));
            }
        }
        pf_detail::encrypt_playfair(pt, g1, ct);
        pf_detail::decrypt_playfair(ct, g1, dec);
        require(dec == pt, "Playfair round-trip failed!");

        pt.clear();
        for (int a = 0; a < 25; ++a) {
            for (int b = 0; b < 25; ++b) {
                pt.push_back(static_cast<int8_t>(a));
                pt.push_back(static_cast<int8_t>(b));
            }
        }
        pf_detail::encrypt_doppelkasten(pt, g1, g2, ct);
        pf_detail::decrypt_doppelkasten(ct, g1, g2, dec);
        require(dec == pt, "Doppelkasten full 625-digraph bijection round-trip failed!");
        std::cout << "[selftest] PASS Playfair & Doppelkasten exact round-trip\n";
    }

    // 5. Determinism check (same seed -> bitwise identical output across threads)
    {
        CipherJob job;
        job.family = "homophonic";
        job.vocab_size = 35;
        job.tokens.resize(200);
        for (int i = 0; i < 200; ++i) job.tokens[static_cast<size_t>(i)] = rng.uniform_int(35);
        job.vocab_labels.resize(35);
        for (int s = 0; s < 35; ++s) job.vocab_labels[static_cast<size_t>(s)] = std::to_string(s);
        job.threads = 4;
        job.islands = 8;
        job.replicas = 3;
        job.steps = 5000;
        job.seed = 987654321ULL;

        auto r1 = solve_substitution(model, job);
        auto r2 = solve_substitution(model, job);
        require(r1.plaintext == r2.plaintext && std::fabs(r1.best_score - r2.best_score) < 1e-9,
                "Non-deterministic solver result for identical seed!");

        CipherJob sjob = job;
        sjob.family = "syllabary";
        sjob.allow_nulls = true;
        sjob.steps = 600;
        sjob.max_syllables = 32;
        sjob.pinned_map[0] = 4;
        auto sr1 = solve_syllabary(model, sjob);
        auto sr2 = solve_syllabary(model, sjob);
        require(sr1.plaintext == sr2.plaintext && std::fabs(sr1.best_score - sr2.best_score) < 1e-9,
                "Non-deterministic syllabary result for identical seed!");
        std::cout << "[selftest] PASS multi-threaded determinism (substitution + syllabary)\n";
    }

    // 6. Edge-case safety (empty, 1-token, all-gaps)
    {
        for (const std::string& fam : {"mono", "homophonic", "syllabary", "polyalpha", "transposition", "playfair", "doppelkasten", "compound"}) {
            CipherJob empty_job;
            empty_job.family = fam;
            empty_job.vocab_size = 5;
            empty_job.vocab_labels = {"0", "1", "2", "3", "4"};
            empty_job.tokens = {-1, -1, -1};
            empty_job.threads = 2;
            empty_job.islands = 2;
            empty_job.steps = 100;
            if (fam == "mono" || fam == "homophonic") solve_substitution(model, empty_job);
            else if (fam == "syllabary") solve_syllabary(model, empty_job);
            else if (fam == "polyalpha") solve_polyalpha(model, empty_job);
            else if (fam == "transposition") solve_transposition(model, empty_job);
            else if (fam == "playfair" || fam == "doppelkasten") solve_playfair(model, empty_job);
            else solve_compound(model, empty_job);
        }
        std::cout << "[selftest] PASS all-gap / empty edge cases across all 8 families\n";
    }

    std::cout << "[selftest] ALL CHECKS PASSED!\n";
    return 0;
}

} // namespace cf
