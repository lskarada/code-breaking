#pragma once

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <string>
#include <thread>
#include <vector>

#include "json_lite.hpp"

namespace cf {

struct TracePoint {
    int64_t step = 0;
    int64_t evals = 0;
    double best_score = 0.0;
    double score_per_char = 0.0;
};

struct CandidateSolution {
    double score = -1e18;
    double score_per_char = -1e9;
    std::string plaintext;
    json::Value key_info;
    double null_fraction = 0.0;
    int ocr_repair_count = 0;
};

struct SymbolStability {
    int sym_id = 0;
    std::string label;
    int count = 0;
    std::string consensus_char;
    double agreement = 0.0; // fraction of islands agreeing with consensus_char
};

struct OcrRepair {
    int pos = 0;
    int32_t from_sym = 0;
    int32_t to_sym = 0;
};

struct SolveResult {
    std::string family;
    std::string lang;
    double best_score = -1e18;
    double best_score_per_char = -1e9;
    double expected_char_lp = -2.2;
    std::string plaintext;
    json::Value key_info;
    double null_fraction = 0.0;
    std::vector<OcrRepair> ocr_repairs;
    std::vector<CandidateSolution> top_k;
    std::vector<SymbolStability> symbol_stability;
    std::vector<float> position_residuals;
    std::vector<TracePoint> trace;
    uint64_t total_evals = 0;
    double elapsed_ms = 0.0;
    double evals_per_sec = 0.0;
    uint64_t seed = 0;
    int threads_used = 1;
    int islands_used = 1;
};

inline int resolve_threads(int req) {
    if (req > 0) return req;
    unsigned int hc = std::thread::hardware_concurrency();
    return hc > 0 ? static_cast<int>(hc) : 4;
}

inline std::vector<double> make_temp_ladder(int replicas, double t_max, double t_min) {
    std::vector<double> temps(static_cast<size_t>(replicas), t_min);
    if (replicas == 1) {
        temps[0] = t_min;
        return temps;
    }
    double ratio = std::max(1e-6, t_min / std::max(1e-6, t_max));
    for (int r = 0; r < replicas; ++r) {
        double frac = static_cast<double>(r) / static_cast<double>(replicas - 1);
        temps[static_cast<size_t>(r)] = t_max * std::pow(ratio, frac);
    }
    return temps;
}

inline json::Value solve_result_to_json(const SolveResult& r) {
    auto obj = json::Value::make_object();
    obj.oval["family"] = json::Value::make_str(r.family);
    obj.oval["lang"] = json::Value::make_str(r.lang);
    obj.oval["best_score"] = json::Value::make_num(r.best_score);
    obj.oval["best_score_per_char"] = json::Value::make_num(r.best_score_per_char);
    obj.oval["expected_char_lp"] = json::Value::make_num(r.expected_char_lp);
    obj.oval["plaintext"] = json::Value::make_str(r.plaintext);
    obj.oval["key_info"] = r.key_info;
    obj.oval["null_fraction"] = json::Value::make_num(r.null_fraction);
    obj.oval["total_evals"] = json::Value::make_int(static_cast<int64_t>(r.total_evals));
    obj.oval["elapsed_ms"] = json::Value::make_num(r.elapsed_ms);
    obj.oval["evals_per_sec"] = json::Value::make_num(r.evals_per_sec);
    obj.oval["seed"] = json::Value::make_int(static_cast<int64_t>(r.seed));
    obj.oval["threads_used"] = json::Value::make_int(r.threads_used);
    obj.oval["islands_used"] = json::Value::make_int(r.islands_used);

    auto rep_arr = json::Value::make_array();
    for (const auto& rep : r.ocr_repairs) {
        auto ro = json::Value::make_object();
        ro.oval["pos"] = json::Value::make_int(rep.pos);
        ro.oval["from_sym"] = json::Value::make_int(rep.from_sym);
        ro.oval["to_sym"] = json::Value::make_int(rep.to_sym);
        rep_arr.aval.push_back(std::move(ro));
    }
    obj.oval["ocr_repairs"] = std::move(rep_arr);

    auto tk = json::Value::make_array();
    for (const auto& c : r.top_k) {
        auto co = json::Value::make_object();
        co.oval["score"] = json::Value::make_num(c.score);
        co.oval["score_per_char"] = json::Value::make_num(c.score_per_char);
        co.oval["plaintext"] = json::Value::make_str(c.plaintext);
        co.oval["key_info"] = c.key_info;
        co.oval["null_fraction"] = json::Value::make_num(c.null_fraction);
        co.oval["ocr_repair_count"] = json::Value::make_int(c.ocr_repair_count);
        tk.aval.push_back(std::move(co));
    }
    obj.oval["top_k"] = std::move(tk);

    auto stab = json::Value::make_array();
    for (const auto& s : r.symbol_stability) {
        auto so = json::Value::make_object();
        so.oval["sym_id"] = json::Value::make_int(s.sym_id);
        so.oval["label"] = json::Value::make_str(s.label);
        so.oval["count"] = json::Value::make_int(s.count);
        so.oval["consensus_char"] = json::Value::make_str(s.consensus_char);
        so.oval["agreement"] = json::Value::make_num(s.agreement);
        stab.aval.push_back(std::move(so));
    }
    obj.oval["symbol_stability"] = std::move(stab);

    auto res_arr = json::Value::make_array();
    res_arr.aval.reserve(r.position_residuals.size());
    for (float rv : r.position_residuals) {
        res_arr.aval.push_back(json::Value::make_num(std::round(rv * 1000.0) / 1000.0));
    }
    obj.oval["position_residuals"] = std::move(res_arr);

    auto tr = json::Value::make_array();
    for (const auto& pt : r.trace) {
        auto to = json::Value::make_object();
        to.oval["step"] = json::Value::make_int(pt.step);
        to.oval["evals"] = json::Value::make_int(pt.evals);
        to.oval["best_score"] = json::Value::make_num(pt.best_score);
        to.oval["score_per_char"] = json::Value::make_num(pt.score_per_char);
        tr.aval.push_back(std::move(to));
    }
    obj.oval["trace"] = std::move(tr);

    return obj;
}

} // namespace cf
