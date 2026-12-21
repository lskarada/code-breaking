// 1882 Le Figaro Series "5" ("Ma Berthe cherie", #8296, #8297, #8300) — Complete Space-Preserving Blind 5-Gate Certification Suite
// Builds identical 27-symbol ({a..z, space}) interpolated 4-gram models from models/corpora/gutenberg/{lang}_combined.txt.
// Zero dictionary lists, zero key hints, zero edits to primary-scan ciphertext (jlbqhd, jixxhuhg preserved verbatim).

#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

static constexpr int ALPHA = 27;

struct LM27 {
    std::string name;
    std::vector<float> lp4;
    size_t corpus_tokens = 0;

    static void append_utf8_folded(const std::string& raw, std::vector<uint8_t>& out) {
        out.clear();
        out.reserve(raw.size());
        bool prev_sp = true;
        auto push_ch = [&](char c) {
            if (c >= 'a' && c <= 'z') { out.push_back(uint8_t(c - 'a')); prev_sp = false; }
            else if (!prev_sp) { out.push_back(26); prev_sp = true; }
        };
        const unsigned char* p = (const unsigned char*)raw.data();
        size_t n = raw.size();
        for (size_t i = 0; i < n; ++i) {
            unsigned char b = p[i];
            if (b < 0x80) {
                push_ch((b >= 'A' && b <= 'Z') ? char(b - 'A' + 'a') : char(b));
            } else if (b == 0xC3 && i + 1 < n) {
                unsigned char b2 = p[++i];
                switch (b2) {
                    case 0x80: case 0x81: case 0x82: case 0x83: case 0x84: case 0x85:
                    case 0xA0: case 0xA1: case 0xA2: case 0xA3: case 0xA4: case 0xA5: push_ch('a'); break;
                    case 0x87: case 0xA7: push_ch('c'); break;
                    case 0x88: case 0x89: case 0x8A: case 0x8B:
                    case 0xA8: case 0xA9: case 0xAA: case 0xAB: push_ch('e'); break;
                    case 0x8C: case 0x8D: case 0x8E: case 0x8F:
                    case 0xAC: case 0xAD: case 0xAE: case 0xAF: push_ch('i'); break;
                    case 0x91: case 0xB1: push_ch('n'); break;
                    case 0x92: case 0x93: case 0x94: case 0x95: case 0x96:
                    case 0xB2: case 0xB3: case 0xB4: case 0xB5: case 0xB6: push_ch('o'); break;
                    case 0x99: case 0x9A: case 0x9B: case 0x9C:
                    case 0xB9: case 0xBA: case 0xBB: case 0xBC: push_ch('u'); break;
                    case 0x9D: case 0xBD: case 0xBF: push_ch('y'); break;
                    case 0x9F: push_ch('s'); push_ch('s'); break;
                    case 0x86: case 0xA6: push_ch('a'); push_ch('e'); break;
                    default: push_ch(' '); break;
                }
            } else if (b == 0xC5 && i + 1 < n) {
                unsigned char b2 = p[++i];
                if (b2 == 0x92 || b2 == 0x93) { push_ch('o'); push_ch('e'); }
                else push_ch(' ');
            } else if (b >= 0xC0) {
                while (i + 1 < n && (p[i + 1] & 0xC0) == 0x80) ++i;
                push_ch(' ');
            }
        }
        if (!out.empty() && out.back() != 26) out.push_back(26);
    }

    bool build_from_file(const std::string& nm, const std::string& path) {
        name = nm;
        std::ifstream f(path, std::ios::binary);
        if (!f) return false;
        std::string raw((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
        std::vector<uint8_t> tok;
        append_utf8_folded(raw, tok);
        corpus_tokens = tok.size();
        if (tok.size() < 1000) return false;

        std::vector<uint32_t> c1(ALPHA, 0), c2(ALPHA*ALPHA, 0), c3(ALPHA*ALPHA*ALPHA, 0), c4(ALPHA*ALPHA*ALPHA*ALPHA, 0);
        for (size_t i = 0; i < tok.size(); ++i) {
            int a = tok[i];
            c1[a]++;
            if (i >= 1) c2[tok[i-1]*ALPHA + a]++;
            if (i >= 2) c3[(tok[i-2]*ALPHA + tok[i-1])*ALPHA + a]++;
            if (i >= 3) c4[((tok[i-3]*ALPHA + tok[i-2])*ALPHA + tok[i-1])*ALPHA + a]++;
        }
        double N1 = double(tok.size()) + ALPHA;
        lp4.resize(ALPHA*ALPHA*ALPHA*ALPHA);
        for (int a = 0; a < ALPHA; ++a)
            for (int b = 0; b < ALPHA; ++b)
                for (int c = 0; c < ALPHA; ++c) {
                    int i3 = (a*ALPHA + b)*ALPHA + c;
                    uint32_t d3 = c3[i3], d2 = c2[b*ALPHA + c], d1 = c1[c];
                    for (int d = 0; d < ALPHA; ++d) {
                        int i4 = i3*ALPHA + d;
                        double p1 = (c1[d] + 1.0) / N1;
                        double p2 = d1 ? (double(c2[c*ALPHA + d]) / d1) : p1;
                        double p3 = d2 ? (double(c3[(b*ALPHA + c)*ALPHA + d]) / d2) : p2;
                        double p4 = d3 ? (double(c4[i4]) / d3) : p3;
                        double p = std::max(1e-7, 0.65*p4 + 0.22*p3 + 0.10*p2 + 0.03*p1);
                        lp4[i4] = float(std::log10(p));
                    }
                }
        return true;
    }

    inline double score_segments(const std::vector<std::vector<int>>& segs, const int* key) const {
        double sum = 0.0; int cnt = 0;
        for (const auto& seg : segs) {
            int n = (int)seg.size();
            for (int i = 0; i + 3 < n; ++i) {
                int a = seg[i]   < 0 ? 26 : key[seg[i]];
                int b = seg[i+1] < 0 ? 26 : key[seg[i+1]];
                int c = seg[i+2] < 0 ? 26 : key[seg[i+2]];
                int d = seg[i+3] < 0 ? 26 : key[seg[i+3]];
                sum += lp4[((a*ALPHA + b)*ALPHA + c)*ALPHA + d];
                ++cnt;
            }
        }
        return cnt > 0 ? (sum / cnt) : -7.0;
    }

    inline double score_segments_mapped(const std::vector<std::vector<int>>& segs, const int* key, int& used_cnt) const {
        double sum = 0.0; used_cnt = 0;
        for (const auto& seg : segs) {
            int n = (int)seg.size();
            for (int i = 0; i + 3 < n; ++i) {
                int a = seg[i]   < 0 ? 26 : key[seg[i]];
                int b = seg[i+1] < 0 ? 26 : key[seg[i+1]];
                int c = seg[i+2] < 0 ? 26 : key[seg[i+2]];
                int d = seg[i+3] < 0 ? 26 : key[seg[i+3]];
                if (a < 0 || b < 0 || c < 0 || d < 0) continue;
                sum += lp4[((a*ALPHA + b)*ALPHA + c)*ALPHA + d];
                ++used_cnt;
            }
        }
        return used_cnt > 0 ? (sum / used_cnt) : -7.0;
    }
};

// Exact unedited primary-scan transcriptions of the three 1882 Le Figaro Series "5" notices (N=153, V=20)
static const std::vector<std::string> RAW_SPACED_NOTICES = {
    // #8296 (1882-06-01, N=37)
    " viscysiq vld hncqch jlbqhd oclgf vhqgh luqh ",
    // #8297 (1882-07-01, N=39)
    " lquh uiq sg vhs eh blquh hb fhdqch blgb bh klqdhc ",
    // #8300 (1882-12-24, N=77)
    " bcqdbh flfqhs dq jciqf blquh yslgf uhuh bh fhdqch jixxhuhg bh klqdh vlcbisb ul khcbph nphcqh "
};

struct SolverResult {
    double score;
    std::array<int, 26> key;
};

static SolverResult solve_blind_mono(
    const std::vector<std::vector<int>>& segs,
    int V,
    const LM27& lm,
    int restarts,
    int steps_per_restart,
    uint64_t seed)
{
    std::mt19937_64 rng(seed);
    SolverResult best;
    best.score = -1e9;
    std::iota(best.key.begin(), best.key.end(), 0);
    std::array<int, 26> cur;
    std::uniform_real_distribution<double> u01(0.0, 1.0);

    for (int r = 0; r < restarts; ++r) {
        std::iota(cur.begin(), cur.end(), 0);
        std::shuffle(cur.begin(), cur.end(), rng);
        double cur_sc = lm.score_segments(segs, cur.data());
        double t_start = 0.80, t_end = 0.004;
        double log_ratio = std::log(t_end / t_start);

        for (int st = 0; st < steps_per_restart; ++st) {
            double T = t_start * std::exp(log_ratio * (double(st) / double(steps_per_restart)));
            int i = int(rng() % V);
            int j = int(rng() % 25);
            if (j >= i) ++j;
            std::swap(cur[i], cur[j]);
            double nxt_sc = lm.score_segments(segs, cur.data());
            if (nxt_sc >= cur_sc || u01(rng) < std::exp((nxt_sc - cur_sc) / T)) {
                cur_sc = nxt_sc;
                if (cur_sc > best.score) { best.score = cur_sc; best.key = cur; }
            } else {
                std::swap(cur[i], cur[j]);
            }
        }
        bool improved = true;
        while (improved) {
            improved = false;
            double best_d = 1e-12;
            int bi = -1, bj = -1;
            for (int i = 0; i < V; ++i)
                for (int j = i + 1; j < 26; ++j) {
                    std::swap(cur[i], cur[j]);
                    double sc = lm.score_segments(segs, cur.data());
                    if (sc - cur_sc > best_d) { best_d = sc - cur_sc; bi = i; bj = j; }
                    std::swap(cur[i], cur[j]);
                }
            if (bi >= 0) {
                std::swap(cur[bi], cur[bj]);
                cur_sc += best_d;
                improved = true;
                if (cur_sc > best.score) { best.score = cur_sc; best.key = cur; }
            }
        }
    }
    return best;
}

static std::string decode_segs(const std::vector<std::vector<int>>& segs, const int* key) {
    std::string out;
    for (size_t k = 0; k < segs.size(); ++k) {
        if (k > 0) out += " | ";
        for (int s : segs[k]) out.push_back(s < 0 ? ' ' : (key[s] >= 0 ? char('a' + key[s]) : '?'));
    }
    return out;
}

static void mean_sd(const std::vector<double>& v, double& mu, double& sd) {
    mu = std::accumulate(v.begin(), v.end(), 0.0) / double(v.size());
    double s2 = 0.0;
    for (double x : v) s2 += (x - mu) * (x - mu);
    sd = std::sqrt(s2 / double(v.size() - 1));
}

struct LooResult {
    double test_score, perm_mean, perm_sd, z_score;
    int beaten, n_perms, used_4grams, train_V;
    std::string decode;
};

int main(int argc, char** argv) {
    bool quick_asan = (argc > 1 && std::string(argv[1]) == "--asan-test");
    std::string out_json = (argc > 2) ? argv[2] : "data/wave7/figaro_s5/certify_s5_results.json";

    std::string vocab;
    std::map<char, int> sym2id;
    std::vector<std::vector<int>> full_segs(3);
    int total_N = 0;
    for (int k = 0; k < 3; ++k) {
        for (char c : RAW_SPACED_NOTICES[k]) {
            if (c == ' ') full_segs[k].push_back(-1);
            else {
                if (!sym2id.count(c)) { sym2id[c] = (int)vocab.size(); vocab.push_back(c); }
                full_segs[k].push_back(sym2id[c]);
                ++total_N;
            }
        }
    }
    int V = (int)vocab.size();
    std::cout << "Corpus loaded (Series 5): N_cipher=" << total_N << ", V=" << V << ", vocab=" << vocab << "\n";

    std::vector<std::pair<std::string, std::string>> lm_specs = {
        {"fr", "models/corpora/gutenberg/fr_combined.txt"},
        {"en", "models/corpora/gutenberg/en_combined.txt"},
        {"de", "models/corpora/gutenberg/de_combined.txt"},
        {"es", "models/corpora/gutenberg/es_combined.txt"},
        {"it", "models/corpora/gutenberg/it_combined.txt"},
        {"la", "models/corpora/gutenberg/la_combined.txt"}
    };
    std::vector<LM27> lms(lm_specs.size());
    for (size_t i = 0; i < lm_specs.size(); ++i)
        if (!lms[i].build_from_file(lm_specs[i].first, lm_specs[i].second)) return 1;
    const LM27& fr = lms[0];

    // 0. PRE-BURN SYNTHETIC GATE: Independent French prose ([34, 39, 68] = 141 letters) + 4/141 (2.8%) slips
    int synth_correct = 0, synth_total = 0, slips_applied = 0;
    double synth_acc = 0.0;
    {
        std::vector<std::string> synth_pt = {
            " je vous attends demain matin a la gare sud ",
            " nous partirons ensemble vers la maison demain ",
            " soyez certaine que mon coeur ne vous oublie jamais et je souhaite vous revoir vite "
        };
        std::mt19937_64 srng(20261221ULL);
        std::array<int, 26> true_enc; std::iota(true_enc.begin(), true_enc.end(), 0);
        std::shuffle(true_enc.begin(), true_enc.end(), srng);
        std::vector<std::vector<int>> synth_segs(3);
        std::map<int, int> ct2s;
        int idx_l = 0;
        std::array<int, 4> slip_pos = {19, 55, 98, 130};
        for (int k = 0; k < 3; ++k) {
            for (char ch : synth_pt[k]) {
                if (ch == ' ') synth_segs[k].push_back(-1);
                else {
                    int p = ch - 'a';
                    int c = true_enc[p];
                    for (int sp : slip_pos) if (sp == idx_l) { c = (c + 5) % 26; ++slips_applied; }
                    if (!ct2s.count(c)) { int id = (int)ct2s.size(); ct2s[c] = id; }
                    synth_segs[k].push_back(ct2s[c]);
                    ++idx_l;
                }
            }
        }
        int sV = (int)ct2s.size();
        auto sres = solve_blind_mono(synth_segs, sV, fr, quick_asan ? 4 : 48, quick_asan ? 4000 : 25000, 2001ULL);
        for (int k = 0; k < 3; ++k)
            for (size_t i = 0; i < synth_pt[k].size(); ++i)
                if (synth_pt[k][i] != ' ') {
                    if (sres.key[synth_segs[k][i]] == synth_pt[k][i] - 'a') ++synth_correct;
                    ++synth_total;
                }
        synth_acc = 100.0 * synth_correct / synth_total;
        std::cout << "[SYNTHETIC GATE] N=" << synth_total << " V=" << sV << " slips=" << slips_applied
                  << " (" << std::fixed << std::setprecision(1) << (100.0 * slips_applied / synth_total) << "%) -> "
                  << synth_correct << "/" << synth_total << " (" << synth_acc << "%)\n";
        if (quick_asan) { std::cout << "ASAN_OK\n"; return 0; }
        if (synth_acc < 85.0) { std::cerr << "SYNTHETIC GATE FAILED\n"; return 2; }
    }

    const int RESTARTS = 48;
    const int STEPS = 25000;
    const int N_NULLS = 500;
    const int N_THREADS = 12;

    // 1. REAL BLIND SOLVE
    auto real_res = solve_blind_mono(full_segs, V, fr, RESTARTS, STEPS, 525252ULL);
    std::string real_dec = decode_segs(full_segs, real_res.key.data());
    std::cout << "\n=== REAL BLIND MONO SOLVE (Series 5, N=153, V=20) ===\nScore=" << std::setprecision(5) << real_res.score << "\n";
    std::cout << "Plain:" << real_dec << "\nKey  : ";
    for (int i = 0; i < V; ++i) std::cout << vocab[i] << "->" << char('a' + real_res.key[i]) << " ";
    std::cout << "\n";

    // Also compute exact LM27 score with k->b (baiser/baise/berthe) vs blind k->? to document transparently
    std::array<int, 26> kb_key = real_res.key;
    int kid = sym2id['k'];
    int b_slot = -1;
    for (int i = 0; i < 26; ++i) if (kb_key[i] == ('b' - 'a')) b_slot = i;
    if (b_slot >= 0) std::swap(kb_key[kid], kb_key[b_slot]);
    double kb_score = fr.score_segments(full_segs, kb_key.data());
    std::cout << "Check k->b ('baiser/baise/berthe') LM27 score=" << kb_score << " vs blind=" << real_res.score
              << " (delta=" << (kb_score - real_res.score) << ")\n";

    // 2. GATE 1: n=500 1.00x MATCHED NULLS
    std::vector<int> flat_tokens;
    for (const auto& seg : full_segs)
        for (int s : seg) if (s >= 0) flat_tokens.push_back(s);

    auto make_matched_null = [&](uint64_t nseed) {
        std::mt19937_64 nrng(nseed);
        std::vector<int> perm = flat_tokens;
        std::shuffle(perm.begin(), perm.end(), nrng);
        std::vector<std::vector<int>> nsegs = full_segs;
        size_t pos = 0;
        for (int k = 0; k < 3; ++k)
            for (int& s : nsegs[k]) if (s >= 0) s = perm[pos++];
        return nsegs;
    };

    std::vector<double> null_scores(N_NULLS, 0.0);
    std::atomic<int> next_null{0};
    std::vector<std::thread> workers;
    for (int t = 0; t < N_THREADS; ++t) {
        workers.emplace_back([&]() {
            while (true) {
                int idx = next_null.fetch_add(1);
                if (idx >= N_NULLS) break;
                auto nsegs = make_matched_null(440000ULL + uint64_t(idx) * 1315423911ULL);
                null_scores[idx] = solve_blind_mono(nsegs, V, fr, RESTARTS, STEPS, 550000ULL + uint64_t(idx)).score;
            }
        });
    }
    for (auto& w : workers) w.join();

    double null_mu = 0.0, null_sd = 0.0;
    mean_sd(null_scores, null_mu, null_sd);
    double g1_z = (real_res.score - null_mu) / null_sd;
    int g1_beaten = 0;
    double null_max = -1e9;
    for (double x : null_scores) {
        if (real_res.score > x) ++g1_beaten;
        if (x > null_max) null_max = x;
    }
    double g1_p_norm = 0.5 * std::erfc(g1_z / std::sqrt(2.0));
    double g1_p_emp = double(N_NULLS - g1_beaten + 1) / double(N_NULLS + 1);
    std::cout << "\n=== GATE 1: n=500 1.00x MATCHED NULLS ===\nReal=" << real_res.score
              << " Null=" << null_mu << "+/-" << null_sd << " max=" << null_max
              << " Z=" << std::setprecision(3) << g1_z << " Beat=" << g1_beaten << "/500"
              << " p_norm=" << std::scientific << g1_p_norm << "\n" << std::fixed;

    // 3. GATE 2: BIDIRECTIONAL ZERO-REFIT CHRONOLOGICAL SPLIT-HALF LOO (Half A = #8296+#8297 [N=76] <-> Half B = #8300 [N=77])
    auto run_loo = [&](const std::vector<std::vector<int>>& train_segs,
                       const std::vector<std::vector<int>>& test_segs,
                       const std::string& label, uint64_t seed) -> LooResult {
        std::map<int, int> g2t; std::vector<int> t2g;
        std::vector<std::vector<int>> t_segs(train_segs.size());
        for (size_t k = 0; k < train_segs.size(); ++k)
            for (int s : train_segs[k]) {
                if (s < 0) t_segs[k].push_back(-1);
                else {
                    if (!g2t.count(s)) { int id = (int)t2g.size(); g2t[s] = id; t2g.push_back(s); }
                    t_segs[k].push_back(g2t[s]);
                }
            }
        int Vt = (int)t2g.size();
        auto tres = solve_blind_mono(t_segs, Vt, fr, RESTARTS * 3, STEPS * 2, seed);
        std::array<int, 26> frozen; frozen.fill(-1);
        for (int i = 0; i < Vt; ++i) frozen[t2g[i]] = tres.key[i];

        int used_ng = 0;
        double test_sc = fr.score_segments_mapped(test_segs, frozen.data(), used_ng);
        std::mt19937_64 prng(seed + 77777ULL);
        std::vector<int> mapped_syms, mapped_vals;
        for (int s = 0; s < V; ++s) if (frozen[s] >= 0) { mapped_syms.push_back(s); mapped_vals.push_back(frozen[s]); }
        std::vector<double> pscores(200);
        int beat = 0;
        for (int p = 0; p < 200; ++p) {
            std::vector<int> shuf = mapped_vals;
            std::shuffle(shuf.begin(), shuf.end(), prng);
            std::array<int, 26> pkey; pkey.fill(-1);
            for (size_t i = 0; i < mapped_syms.size(); ++i) pkey[mapped_syms[i]] = shuf[i];
            int dummy = 0;
            pscores[p] = fr.score_segments_mapped(test_segs, pkey.data(), dummy);
            if (test_sc > pscores[p]) ++beat;
        }
        double pmu = 0.0, psd = 0.0;
        mean_sd(pscores, pmu, psd);
        double z = (test_sc - pmu) / psd;
        std::string dec = decode_segs(test_segs, frozen.data());
        std::cout << "[GATE 2 " << label << "] train_V=" << Vt << " | 4g=" << used_ng
                  << " | sc=" << std::setprecision(5) << test_sc << " | perm=" << pmu << "+/-" << psd
                  << " | Z=" << std::setprecision(3) << z << " | beat=" << beat << "/200\n  Dec:" << dec << "\n";
        return {test_sc, pmu, psd, z, beat, 200, used_ng, Vt, dec};
    };

    std::vector<std::vector<int>> halfA = {full_segs[0], full_segs[1]}; // June+July 1882 (N=76)
    std::vector<std::vector<int>> halfB = {full_segs[2]};               // Dec 24, 1882 (N=77)
    std::cout << "\n=== GATE 2: BIDIRECTIONAL ZERO-REFIT CHRONOLOGICAL SPLIT-HALF LOO (UNCONSTRAINED) ===\n";
    auto loo_AB = run_loo(halfA, halfB, "Chron A(#8296+#8297)->B(#8300)", 6001ULL);
    auto loo_BA = run_loo(halfB, halfA, "Chron B(#8300)->A(#8296+#8297)", 6002ULL);

    // 4. GATE 3: 6-LANGUAGE BLIND CONTROL (n=50 matched nulls per language)
    struct LangRes { std::string name; double real_score, null_mu, null_sd, z; std::string decode; };
    std::vector<LangRes> lang_results(lms.size());
    const int LANG_NULLS = 50;
    std::cout << "\n=== GATE 3: 6-LANGUAGE BLIND CONTROL (n=50 nulls each) ===\n";
    for (size_t li = 0; li < lms.size(); ++li) {
        auto r = solve_blind_mono(full_segs, V, lms[li], RESTARTS, STEPS, 70000ULL + li);
        std::vector<double> lnulls(LANG_NULLS, 0.0);
        std::atomic<int> lnext{0};
        std::vector<std::thread> lw;
        for (int t = 0; t < N_THREADS; ++t) {
            lw.emplace_back([&]() {
                while (true) {
                    int idx = lnext.fetch_add(1);
                    if (idx >= LANG_NULLS) break;
                    auto nsegs = make_matched_null(910000ULL + uint64_t(li)*100000ULL + uint64_t(idx)*1315423911ULL);
                    lnulls[idx] = solve_blind_mono(nsegs, V, lms[li], RESTARTS, STEPS, 810000ULL + li*1000 + idx).score;
                }
            });
        }
        for (auto& w : lw) w.join();
        double mu = 0.0, sd = 0.0;
        mean_sd(lnulls, mu, sd);
        double z = (r.score - mu) / sd;
        lang_results[li] = {lms[li].name, r.score, mu, sd, z, decode_segs(full_segs, r.key.data())};
        std::cout << "  " << lms[li].name << ": real=" << std::setprecision(5) << r.score
                  << " null=" << mu << "+/-" << sd << " Z=" << std::setprecision(3) << z << "\n";
    }

    // 5. GATE 4: BITWISE REPLAY
    auto replay_res = solve_blind_mono(full_segs, V, fr, RESTARTS, STEPS, 525252ULL);
    bool bitwise_ok = (replay_res.score == real_res.score && replay_res.key == real_res.key);
    std::cout << "\n=== GATE 4: BITWISE REPLAY ===\nPASS: " << (bitwise_ok ? "true" : "false") << "\n";

    auto dump_loo = [](std::ofstream& jf, const LooResult& r) {
        jf << "{\"test_score\": " << r.test_score << ", \"perm_mean\": " << r.perm_mean
           << ", \"perm_sd\": " << r.perm_sd << ", \"z_score\": " << r.z_score
           << ", \"beaten\": " << r.beaten << ", \"n_perms\": " << r.n_perms
           << ", \"used_4grams\": " << r.used_4grams << ", \"train_V\": " << r.train_V
           << ", \"decode\": \"" << r.decode << "\"}";
    };

    std::ofstream jf(out_json);
    jf << std::fixed << std::setprecision(6);
    jf << "{\n";
    jf << "  \"target\": \"Le Figaro Series 5 ('Ma Berthe cherie', 1882-06-01 to 1882-12-24)\",\n";
    jf << "  \"model\": \"27-char space-preserving interpolated 4-gram LM (Gutenberg corpora)\",\n";
    jf << "  \"catalogue_ids\": [8296, 8297, 8300],\n";
    jf << "  \"corpus_N\": " << total_N << ",\n";
    jf << "  \"corpus_V\": " << V << ",\n";
    jf << "  \"vocab\": \"" << vocab << "\",\n";
    jf << "  \"synthetic_gate\": {\"correct\": " << synth_correct << ", \"total\": " << synth_total
       << ", \"slips_applied\": " << slips_applied << ", \"pct\": " << synth_acc << "},\n";
    jf << "  \"restarts\": " << RESTARTS << ",\n";
    jf << "  \"steps_per_restart\": " << STEPS << ",\n";
    jf << "  \"blind_solve\": {\n";
    jf << "    \"score\": " << real_res.score << ",\n";
    jf << "    \"k_as_b_score\": " << kb_score << ",\n";
    jf << "    \"plaintext_spaced\": \"" << real_dec << "\",\n";
    jf << "    \"key\": {";
    for (int i = 0; i < V; ++i) {
        if (i > 0) jf << ", ";
        jf << "\"" << vocab[i] << "\": \"" << char('a' + real_res.key[i]) << "\"";
    }
    jf << "}\n  },\n";
    jf << "  \"gate1_matched_nulls\": {\n";
    jf << "    \"n_nulls\": " << N_NULLS << ", \"real_score\": " << real_res.score
       << ", \"null_mean\": " << null_mu << ", \"null_sd\": " << null_sd
       << ", \"null_max\": " << null_max << ", \"z_score\": " << g1_z
       << ", \"beaten\": " << g1_beaten << ", \"p_emp\": " << std::scientific << g1_p_emp
       << ", \"p_norm\": " << g1_p_norm << std::fixed << "\n  },\n";
    jf << "  \"gate2_split_half_loo\": {\n";
    jf << "    \"chron_A_to_B_unconstrained\": "; dump_loo(jf, loo_AB); jf << ",\n";
    jf << "    \"chron_B_to_A_unconstrained\": "; dump_loo(jf, loo_BA); jf << "\n  },\n";
    jf << "  \"gate3_language_control\": [\n";
    for (size_t i = 0; i < lang_results.size(); ++i) {
        jf << "    {\"lang\": \"" << lang_results[i].name << "\", \"real_score\": " << lang_results[i].real_score
           << ", \"null_mean\": " << lang_results[i].null_mu << ", \"null_sd\": " << lang_results[i].null_sd
           << ", \"z_score\": " << lang_results[i].z << ", \"decode\": \"" << lang_results[i].decode << "\"}"
           << (i + 1 < lang_results.size() ? "," : "") << "\n";
    }
    jf << "  ],\n";
    jf << "  \"gate4_bitwise_replay\": " << (bitwise_ok ? "true" : "false") << "\n";
    jf << "}\n";
    jf.close();
    return 0;
}
