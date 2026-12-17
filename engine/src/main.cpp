#include <chrono>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

#include "cipher_io.hpp"
#include "json_lite.hpp"
#include "ngram.hpp"
#include "solver_compound.hpp"
#include "solver_playfair.hpp"
#include "solver_poly.hpp"
#include "solver_sub.hpp"
#include "solver_syllabary.hpp"
#include "solver_trans.hpp"

namespace cf {
int run_selftest(const std::string& model_path, int n_moves);
}

static void print_usage() {
    std::cerr << "CodeBreaker C++20 Cryptanalysis Engine\n"
              << "Usage:\n"
              << "  codebreaker solve --job <job.json> [--out <res.json>] [--model <file.ngm>]\n"
              << "  codebreaker profile --job <job.json> [--out <prof.json>]\n"
              << "  codebreaker bench --model <file.ngm> [--threads N] [--steps N] [--len L] [--vocab V]\n"
              << "  codebreaker selftest --model <file.ngm> [--moves N]\n";
}

int main(int argc, char** argv) {
    try {
        if (argc < 2) {
            print_usage();
            return 1;
        }
        std::string cmd = argv[1];
        std::string job_path;
        std::string out_path;
        std::string model_override;
        int threads_override = 0;
        int steps_override = 0;
        int bench_len = 500;
        int bench_vocab = 50;
        int selftest_moves = 100000;

        for (int i = 2; i < argc; ++i) {
            std::string a = argv[i];
            auto next = [&]() -> std::string {
                if (i + 1 >= argc) throw std::runtime_error("Missing value for flag: " + a);
                return argv[++i];
            };
            if (a == "--job") job_path = next();
            else if (a == "--out") out_path = next();
            else if (a == "--model") model_override = next();
            else if (a == "--threads") threads_override = std::stoi(next());
            else if (a == "--steps") steps_override = std::stoi(next());
            else if (a == "--len") bench_len = std::stoi(next());
            else if (a == "--vocab") bench_vocab = std::stoi(next());
            else if (a == "--moves") selftest_moves = std::stoi(next());
            else throw std::runtime_error("Unknown argument: " + a);
        }

        if (cmd == "selftest") {
            if (model_override.empty()) throw std::runtime_error("--model required for selftest");
            return cf::run_selftest(model_override, selftest_moves);
        }

        if (cmd == "profile") {
            if (job_path.empty()) throw std::runtime_error("--job required for profile");
            auto job = cf::load_job_json(cf::read_text_file(job_path));
            auto prof = cf::compute_profile(job.tokens, job.vocab_size);
            std::string js = cf::json::dump(cf::profile_to_json(prof), 2);
            if (!out_path.empty()) {
                std::ofstream f(out_path);
                f << js << "\n";
            } else {
                std::cout << js << "\n";
            }
            return 0;
        }

        if (cmd == "bench") {
            if (model_override.empty()) throw std::runtime_error("--model required for bench");
            cf::NgramModel model;
            model.load(model_override);
            cf::CipherJob job;
            job.family = "homophonic";
            job.vocab_size = bench_vocab;
            job.tokens.resize(static_cast<size_t>(bench_len));
            cf::Rng rng(777ULL);
            for (int i = 0; i < bench_len; ++i) {
                job.tokens[static_cast<size_t>(i)] = rng.uniform_int(bench_vocab);
            }
            job.vocab_labels.resize(static_cast<size_t>(bench_vocab));
            for (int s = 0; s < bench_vocab; ++s) job.vocab_labels[static_cast<size_t>(s)] = std::to_string(s);
            job.threads = threads_override;
            job.islands = threads_override > 0 ? threads_override : cf::resolve_threads(0);
            job.replicas = 4;
            job.steps = steps_override > 0 ? steps_override : 200000;
            job.polish = false;
            job.trace_points = 0;

            auto res = cf::solve_substitution(model, job);
            auto out = cf::json::Value::make_object();
            out.oval["threads"] = cf::json::Value::make_int(res.threads_used);
            out.oval["islands"] = cf::json::Value::make_int(res.islands_used);
            out.oval["len"] = cf::json::Value::make_int(bench_len);
            out.oval["vocab"] = cf::json::Value::make_int(bench_vocab);
            out.oval["total_evals"] = cf::json::Value::make_int(static_cast<int64_t>(res.total_evals));
            out.oval["elapsed_ms"] = cf::json::Value::make_num(res.elapsed_ms);
            out.oval["evals_per_sec"] = cf::json::Value::make_num(res.evals_per_sec);
            out.oval["m_evals_per_sec"] = cf::json::Value::make_num(res.evals_per_sec / 1e6);
            std::cout << cf::json::dump(out, 2) << "\n";
            return 0;
        }

        if (cmd == "solve") {
            if (job_path.empty()) throw std::runtime_error("--job required for solve");
            auto job = cf::load_job_json(cf::read_text_file(job_path));
            if (!model_override.empty()) job.model_path = model_override;
            if (threads_override > 0) job.threads = threads_override;
            if (steps_override > 0) job.steps = steps_override;
            if (job.model_path.empty()) throw std::runtime_error("Missing model_path in job or --model");

            cf::NgramModel model;
            model.load(job.model_path);

            cf::SolveResult res;
            if (job.family == "mono" || job.family == "homophonic") {
                res = cf::solve_substitution(model, job);
            } else if (job.family == "syllabary") {
                res = cf::solve_syllabary(model, job);
            } else if (job.family == "polyalpha") {
                res = cf::solve_polyalpha(model, job);
            } else if (job.family == "transposition" || job.family == "double_transposition") {
                res = cf::solve_transposition(model, job);
            } else if (job.family == "playfair" || job.family == "doppelkasten") {
                res = cf::solve_playfair(model, job);
            } else if (job.family == "compound") {
                res = cf::solve_compound(model, job);
            } else {
                throw std::runtime_error("Unsupported cipher family: " + job.family);
            }

            std::string js = cf::json::dump(cf::solve_result_to_json(res), 2);
            if (!out_path.empty()) {
                std::ofstream f(out_path);
                if (!f) throw std::runtime_error("Failed to open output file: " + out_path);
                f << js << "\n";
            } else {
                std::cout << js << "\n";
            }
            return 0;
        }

        throw std::runtime_error("Unknown command: " + cmd);
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << "\n";
        return 2;
    }
}
