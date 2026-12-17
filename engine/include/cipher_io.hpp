#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

#include "json_lite.hpp"

namespace cf {

struct OcrAlt {
    int32_t sym = 0;
    float log_prior = 0.0f; // log P(alt) - log P(primary), typically <= 0
};

struct CipherJob {
    std::vector<int32_t> tokens; // >= 0 symbol id, -1 = explicit gap sentinel
    int vocab_size = 0;
    std::vector<std::string> vocab_labels;

    std::string family = "homophonic"; // mono, homophonic, polyalpha, transposition, double_transposition, playfair, doppelkasten, compound
    std::string model_path;

    // Pinned mapping: sym_id -> plaintext idx (0..A-1) or PT_NULL (-2)
    std::unordered_map<int, int> pinned_map;

    // Null / nomenclator & unigram regularization controls (for mono/homophonic)
    bool allow_nulls = false;
    float max_null_fraction = 0.15f;
    float null_cost_override = 0.0f;  // if < 0, overrides auto mean_char_lp - 0.30
    float unigram_kl_weight = -1.0f;  // if < 0, auto (0.45 for homophonic, 0.0 for mono)

    // Optional soft OCR alternatives per position
    std::vector<std::vector<OcrAlt>> ocr_alts;
    float ocr_prior_weight = 1.0f;

    // Family-specific parameters
    std::string poly_mode = "vigenere"; // vigenere, beaufort, variant, porta, autokey_vig, autokey_beau
    bool poly_reset_on_gap = false;     // reset polyalphabetic key index at every -1 gap sentinel
    int period = 0;                     // 0 = auto-detect
    int min_period = 2;
    int max_period = 20;

    // Syllabary / variable-length substitution parameters (family == "syllabary")
    int max_syllables = 64;             // number of top model bigrams/trigrams added as candidate expansions
    float max_syllable_fraction = 0.32f;// soft cap on fraction of vocab symbols mapped to multi-char strings
    float syllable_type_penalty = 4.0f; // MDL penalty per symbol type using a multi-char expansion
    float expand_credit_margin = 1.15f; // extra-char credit = (-mean_char_lp) - margin (strictly prevents trigram inflation!)
    std::vector<std::string> candidate_strings; // optional domain-specific syllables/nomenclators (e.g. CHE, NON, PER)

    int key_len = 0;     // 0 = auto-scan min_key_len..max_key_len
    int key_len_2 = 0;   // second width for double_transposition
    int min_key_len = 4;
    int max_key_len = 14;

    // Search hyperparameters
    int threads = 0;           // 0 = hardware_concurrency
    int islands = 0;           // 0 = max(threads, 4)
    int replicas = 4;          // parallel tempering replicas per island
    int steps = 250000;        // steps per replica per island
    int time_budget_ms = 0;    // 0 = unlimited (governed by steps)
    double t_max = 8.0;
    double t_min = 0.08;
    int swap_interval = 250;
    uint64_t seed = 42;
    int top_k = 5;
    int trace_points = 40;
    bool polish = true;
};

struct DiagnosticProfile {
    int length = 0;
    int active_tokens = 0;
    int gap_count = 0;
    int vocab_size = 0;
    double ioc = 0.0;
    double even_digraph_ioc = 0.0;
    double odd_digraph_ioc = 0.0;
    double double_letter_rate = 0.0;
    double even_double_rate = 0.0;
    double h1_bits = 0.0;
    double h2_bits = 0.0;
    double gini_freq = 0.0;
    double singleton_fraction = 0.0;
    std::vector<double> periodic_ioc; // index p -> mean IoC for period p (1..30)
};

inline std::string read_text_file(const std::string& path) {
    std::ifstream f(path);
    if (!f) throw std::runtime_error("Failed to open file: " + path);
    std::ostringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

inline CipherJob load_job_json(const std::string& json_text) {
    auto root = json::parse(json_text);
    if (!root.is_object()) throw std::runtime_error("Job JSON root must be an object");

    CipherJob job;
    job.family = root.get_str("family", "homophonic");
    job.model_path = root.get_str("model_path", "");

    if (!root.has("tokens") || !root.at("tokens").is_array()) {
        throw std::runtime_error("Job JSON missing integer array 'tokens'");
    }
    const auto& tarr = root.at("tokens").aval;
    job.tokens.reserve(tarr.size());
    int max_tok = -1;
    for (const auto& v : tarr) {
        if (!v.is_number()) throw std::runtime_error("Non-numeric entry in 'tokens'");
        int32_t id = static_cast<int32_t>(std::llround(v.nval));
        if (id < -1 || id > 65535) throw std::runtime_error("Token id out of valid range [-1, 65535]");
        job.tokens.push_back(id);
        if (id > max_tok) max_tok = id;
    }

    job.vocab_size = static_cast<int>(root.get_int("vocab_size", max_tok + 1));
    if (job.vocab_size < max_tok + 1) job.vocab_size = max_tok + 1;

    if (root.has("vocab_labels") && root.at("vocab_labels").is_array()) {
        for (const auto& lv : root.at("vocab_labels").aval) {
            job.vocab_labels.push_back(lv.is_string() ? lv.sval : "");
        }
    }
    while (static_cast<int>(job.vocab_labels.size()) < job.vocab_size) {
        job.vocab_labels.push_back(std::to_string(job.vocab_labels.size()));
    }

    if (root.has("pinned_map") && root.at("pinned_map").is_object()) {
        for (const auto& [k, v] : root.at("pinned_map").oval) {
            int sym = std::stoi(k);
            int pt = static_cast<int>(std::llround(v.nval));
            job.pinned_map[sym] = pt;
        }
    }

    job.allow_nulls = root.get_bool("allow_nulls", false);
    job.max_null_fraction = static_cast<float>(root.get_double("max_null_fraction", 0.15));
    job.null_cost_override = static_cast<float>(root.get_double("null_cost_override", 0.0));
    job.unigram_kl_weight = static_cast<float>(root.get_double("unigram_kl_weight", -1.0));
    job.ocr_prior_weight = static_cast<float>(root.get_double("ocr_prior_weight", 1.0));

    if (root.has("ocr_alts") && root.at("ocr_alts").is_object()) {
        job.ocr_alts.resize(job.tokens.size());
        for (const auto& [pos_str, arr_val] : root.at("ocr_alts").oval) {
            int pos = std::stoi(pos_str);
            if (pos < 0 || pos >= static_cast<int>(job.tokens.size()) || !arr_val.is_array()) continue;
            for (const auto& item : arr_val.aval) {
                if (!item.is_object()) continue;
                int32_t sym = static_cast<int32_t>(item.get_int("sym", -1));
                float lp = static_cast<float>(item.get_double("log_prior", -1.5));
                if (sym >= 0 && sym < job.vocab_size && sym != job.tokens[static_cast<size_t>(pos)]) {
                    job.ocr_alts[static_cast<size_t>(pos)].push_back(OcrAlt{sym, lp});
                }
            }
        }
    }

    job.poly_mode = root.get_str("poly_mode", "vigenere");
    job.poly_reset_on_gap = root.get_bool("poly_reset_on_gap", false);
    job.period = static_cast<int>(root.get_int("period", 0));
    job.min_period = std::max(1, static_cast<int>(root.get_int("min_period", 2)));
    job.max_period = std::max(job.min_period, static_cast<int>(root.get_int("max_period", 20)));

    job.max_syllables = std::max(0, static_cast<int>(root.get_int("max_syllables", 64)));
    job.max_syllable_fraction = static_cast<float>(root.get_double("max_syllable_fraction", 0.32));
    job.syllable_type_penalty = static_cast<float>(root.get_double("syllable_type_penalty", 4.0));
    job.expand_credit_margin = static_cast<float>(root.get_double("expand_credit_margin", 1.15));
    if (root.has("candidate_strings") && root.at("candidate_strings").is_array()) {
        for (const auto& sv : root.at("candidate_strings").aval) {
            if (sv.is_string() && !sv.sval.empty()) {
                job.candidate_strings.push_back(sv.sval);
            }
        }
    }

    job.key_len = static_cast<int>(root.get_int("key_len", 0));
    job.key_len_2 = static_cast<int>(root.get_int("key_len_2", 0));
    job.min_key_len = std::max(2, static_cast<int>(root.get_int("min_key_len", 4)));
    job.max_key_len = std::max(job.min_key_len, static_cast<int>(root.get_int("max_key_len", 14)));

    job.threads = static_cast<int>(root.get_int("threads", 0));
    job.islands = static_cast<int>(root.get_int("islands", 0));
    job.replicas = std::max(1, static_cast<int>(root.get_int("replicas", 4)));
    job.steps = std::max(100, static_cast<int>(root.get_int("steps", 250000)));
    job.time_budget_ms = std::max(0, static_cast<int>(root.get_int("time_budget_ms", 0)));
    job.t_max = std::max(1e-4, root.get_double("t_max", 8.0));
    job.t_min = std::max(1e-5, std::min(job.t_max, root.get_double("t_min", 0.08)));
    job.swap_interval = std::max(10, static_cast<int>(root.get_int("swap_interval", 250)));
    job.seed = static_cast<uint64_t>(root.get_int("seed", 42));
    job.top_k = std::max(1, static_cast<int>(root.get_int("top_k", 5)));
    job.trace_points = std::max(0, static_cast<int>(root.get_int("trace_points", 40)));
    job.polish = root.get_bool("polish", true);

    return job;
}

inline DiagnosticProfile compute_profile(const std::vector<int32_t>& tokens, int vocab_size) {
    DiagnosticProfile p;
    p.length = static_cast<int>(tokens.size());
    std::vector<int32_t> clean;
    clean.reserve(tokens.size());
    for (int32_t t : tokens) {
        if (t >= 0) clean.push_back(t);
        else ++p.gap_count;
    }
    p.active_tokens = static_cast<int>(clean.size());
    if (p.active_tokens == 0) return p;

    int V = vocab_size;
    for (int32_t t : clean) {
        if (t + 1 > V) V = t + 1;
    }
    std::vector<int> counts(static_cast<size_t>(V), 0);
    for (int32_t t : clean) ++counts[static_cast<size_t>(t)];

    std::vector<int> nonzero;
    int singletons = 0;
    for (int c : counts) {
        if (c > 0) {
            nonzero.push_back(c);
            if (c == 1) ++singletons;
        }
    }
    p.vocab_size = static_cast<int>(nonzero.size());
    p.singleton_fraction = p.vocab_size > 0 ? static_cast<double>(singletons) / p.vocab_size : 0.0;

    // Unigram IoC & H1
    double n = static_cast<double>(p.active_tokens);
    double num = 0.0;
    double h1 = 0.0;
    for (int c : nonzero) {
        num += static_cast<double>(c) * (c - 1);
        double prob = c / n;
        h1 -= prob * std::log2(prob);
    }
    p.ioc = p.active_tokens > 1 ? num / (n * (n - 1.0)) : 0.0;
    p.h1_bits = h1;

    // Gini coefficient of symbol frequencies
    std::sort(nonzero.begin(), nonzero.end());
    double gini_num = 0.0;
    int m = static_cast<int>(nonzero.size());
    for (int i = 0; i < m; ++i) {
        gini_num += (2.0 * (i + 1) - m - 1.0) * nonzero[static_cast<size_t>(i)];
    }
    p.gini_freq = (m > 0 && n > 0.0) ? gini_num / (m * n) : 0.0;

    // Bigram conditional entropy H2 & double-letter rates (respecting gaps)
    std::unordered_map<uint64_t, int> bg_counts;
    int bg_total = 0;
    int doubles = 0;
    for (size_t i = 0; i + 1 < tokens.size(); ++i) {
        if (tokens[i] < 0 || tokens[i + 1] < 0) continue;
        uint64_t key = (static_cast<uint64_t>(tokens[i]) << 32) | static_cast<uint32_t>(tokens[i + 1]);
        ++bg_counts[key];
        ++bg_total;
        if (tokens[i] == tokens[i + 1]) ++doubles;
    }
    p.double_letter_rate = bg_total > 0 ? static_cast<double>(doubles) / bg_total : 0.0;

    if (bg_total > 0) {
        double h_joint = 0.0;
        for (const auto& [_, c] : bg_counts) {
            double prob = static_cast<double>(c) / bg_total;
            h_joint -= prob * std::log2(prob);
        }
        p.h2_bits = std::max(0.0, h_joint - p.h1_bits);
    }

    // Even & odd digraph IoC + even double rate (Playfair signature)
    auto calc_digraph_ioc = [&](int offset, double& dbl_rate_out) -> double {
        std::unordered_map<uint64_t, int> dc;
        int tot = 0;
        int dbls = 0;
        for (size_t i = static_cast<size_t>(offset); i + 1 < clean.size(); i += 2) {
            uint64_t key = (static_cast<uint64_t>(clean[i]) << 32) | static_cast<uint32_t>(clean[i + 1]);
            ++dc[key];
            ++tot;
            if (clean[i] == clean[i + 1]) ++dbls;
        }
        dbl_rate_out = tot > 0 ? static_cast<double>(dbls) / tot : 0.0;
        if (tot <= 1) return 0.0;
        double acc = 0.0;
        for (const auto& [_, c] : dc) acc += static_cast<double>(c) * (c - 1);
        return acc / (static_cast<double>(tot) * (tot - 1.0));
    };
    double odd_dbl = 0.0;
    p.even_digraph_ioc = calc_digraph_ioc(0, p.even_double_rate);
    p.odd_digraph_ioc = calc_digraph_ioc(1, odd_dbl);

    // Periodic IoC for periods 1..30
    int max_p = std::min(30, std::max(1, p.active_tokens / 4));
    p.periodic_ioc.assign(static_cast<size_t>(max_p + 1), 0.0);
    for (int per = 1; per <= max_p; ++per) {
        double sum_ioc = 0.0;
        int valid_cols = 0;
        for (int col = 0; col < per; ++col) {
            std::unordered_map<int32_t, int> col_c;
            int cn = 0;
            for (int i = col; i < p.active_tokens; i += per) {
                ++col_c[clean[static_cast<size_t>(i)]];
                ++cn;
            }
            if (cn > 1) {
                double cnum = 0.0;
                for (const auto& [_, c] : col_c) cnum += static_cast<double>(c) * (c - 1);
                sum_ioc += cnum / (static_cast<double>(cn) * (cn - 1.0));
                ++valid_cols;
            }
        }
        p.periodic_ioc[static_cast<size_t>(per)] = valid_cols > 0 ? sum_ioc / valid_cols : 0.0;
    }

    return p;
}

inline json::Value profile_to_json(const DiagnosticProfile& p) {
    auto obj = json::Value::make_object();
    obj.oval["length"] = json::Value::make_int(p.length);
    obj.oval["active_tokens"] = json::Value::make_int(p.active_tokens);
    obj.oval["gap_count"] = json::Value::make_int(p.gap_count);
    obj.oval["vocab_size"] = json::Value::make_int(p.vocab_size);
    obj.oval["ioc"] = json::Value::make_num(p.ioc);
    obj.oval["even_digraph_ioc"] = json::Value::make_num(p.even_digraph_ioc);
    obj.oval["odd_digraph_ioc"] = json::Value::make_num(p.odd_digraph_ioc);
    obj.oval["double_letter_rate"] = json::Value::make_num(p.double_letter_rate);
    obj.oval["even_double_rate"] = json::Value::make_num(p.even_double_rate);
    obj.oval["h1_bits"] = json::Value::make_num(p.h1_bits);
    obj.oval["h2_bits"] = json::Value::make_num(p.h2_bits);
    obj.oval["gini_freq"] = json::Value::make_num(p.gini_freq);
    obj.oval["singleton_fraction"] = json::Value::make_num(p.singleton_fraction);

    auto parr = json::Value::make_array();
    for (size_t i = 1; i < p.periodic_ioc.size(); ++i) {
        auto e = json::Value::make_object();
        e.oval["period"] = json::Value::make_int(static_cast<int64_t>(i));
        e.oval["ioc"] = json::Value::make_num(p.periodic_ioc[i]);
        parr.aval.push_back(std::move(e));
    }
    obj.oval["periodic_ioc"] = std::move(parr);
    return obj;
}

} // namespace cf
