#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace lp {

static constexpr int A = 29;
static constexpr int A2 = 29 * 29;
static constexpr int A3 = 29 * 29 * 29;
static constexpr int A4 = 29 * 29 * 29 * 29; // 707,281

static constexpr const char* LATIN[29] = {
    "F","U","TH","O","R","C","G","W","H","N",
    "I","J","EO","P","X","S","T","B","E","M",
    "L","NG","OE","D","A","AE","Y","IA","EA"
};

static constexpr int PRIMES[29] = {
    2,3,5,7,11,13,17,19,23,29,
    31,37,41,43,47,53,59,61,67,71,
    73,79,83,89,97,101,103,107,109
};

static constexpr int PRIMES_MOD29[29] = {
    2,3,5,7,11,13,17,19,23,0,
    2,8,12,14,18,24,1,3,9,13,
    15,21,25,2,10,14,16,20,22
};

// Multiplicative inverse mod 29 for 1..28 (0 -> 0)
static constexpr int INV29[29] = {
    0, 1, 15, 10, 22, 6, 5, 25, 11, 13,
    3, 8, 17, 9, 27, 2, 20, 12, 21, 26,
    16, 18, 4, 24, 23, 7, 19, 14, 28
};

static inline int mod29(int x) {
    int r = x % 29;
    return r < 0 ? r + 29 : r;
}

// Fast modular addition/subtraction for a, b in [0, 28]
static inline uint8_t add29(uint8_t a, uint8_t b) {
    int s = static_cast<int>(a) + static_cast<int>(b);
    return static_cast<uint8_t>(s >= 29 ? s - 29 : s);
}

static inline uint8_t sub29(uint8_t a, uint8_t b) {
    int s = static_cast<int>(a) - static_cast<int>(b);
    return static_cast<uint8_t>(s < 0 ? s + 29 : s);
}

static inline uint8_t atbash29(uint8_t a) {
    return static_cast<uint8_t>(28 - a);
}

struct Xoshiro256ss {
    uint64_t s[4];
    explicit Xoshiro256ss(uint64_t seed = 0x9e3779b97f4a7c15ULL) {
        auto splitmix = [&](uint64_t& x) -> uint64_t {
            uint64_t z = (x += 0x9e3779b97f4a7c15ULL);
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            return z ^ (z >> 31);
        };
        uint64_t x = seed;
        for (int i = 0; i < 4; ++i) s[i] = splitmix(x);
    }
    static inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
    inline uint64_t next() {
        const uint64_t result = rotl(s[1] * 5, 7) * 9;
        const uint64_t t = s[1] << 17;
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
        s[2] ^= t;
        s[3] = rotl(s[3], 45);
        return result;
    }
    inline int uniform_int(int bound) {
        return static_cast<int>(next() % static_cast<uint64_t>(bound));
    }
    inline double uniform01() {
        return (next() >> 11) * (1.0 / 9007199254740992.0);
    }
};

struct WordSpan {
    int start;
    int len;
};

struct LPTarget {
    std::string id;
    bool is_solved = false;
    std::vector<uint8_t> runes;
    std::vector<uint8_t> flags; // bit0=word_start, bit1=clause_start, bit2=line_start, bit3=para_start, bit4=page_start
    std::vector<WordSpan> words;
    std::vector<int> rune_word_id;

    void build_spans() {
        words.clear();
        rune_word_id.assign(runes.size(), 0);
        int n = static_cast<int>(runes.size());
        int cur_s = 0;
        for (int i = 0; i < n; ++i) {
            if (i > 0 && (flags[i] & 1)) {
                words.push_back({cur_s, i - cur_s});
                cur_s = i;
            }
            rune_word_id[i] = static_cast<int>(words.size());
        }
        if (n > 0) {
            words.push_back({cur_s, n - cur_s});
        }
    }

    LPTarget reversed_copy() const {
        LPTarget t;
        t.id = id + "_REV";
        t.is_solved = is_solved;
        int n = static_cast<int>(runes.size());
        t.runes.resize(n);
        t.flags.assign(n, 0);
        for (int i = 0; i < n; ++i) {
            t.runes[i] = runes[n - 1 - i];
        }
        if (n > 0) t.flags[0] = 31;
        for (int i = 1; i < n; ++i) {
            // Word boundary before i in reversed corresponds to word boundary before (n - i) in original
            if (flags[n - i] & 1) t.flags[i] |= 1;
            if (flags[n - i] & 2) t.flags[i] |= 2;
            if (flags[n - i] & 4) t.flags[i] |= 4;
            if (flags[n - i] & 8) t.flags[i] |= 8;
            if (flags[n - i] & 16) t.flags[i] |= 16;
        }
        t.build_spans();
        return t;
    }

    LPTarget slice_copy(int start_idx, int end_idx, const std::string& suffix) const {
        LPTarget t;
        t.id = id + suffix;
        t.is_solved = is_solved;
        start_idx = std::max(0, start_idx);
        end_idx = std::min(static_cast<int>(runes.size()), end_idx);
        t.runes.assign(runes.begin() + start_idx, runes.begin() + end_idx);
        t.flags.assign(flags.begin() + start_idx, flags.begin() + end_idx);
        if (!t.flags.empty()) t.flags[0] |= 1;
        t.build_spans();
        return t;
    }
};

struct LPNgramModel {
    float mean_lp = -2.2f;
    float std_lp = 0.2f;
    float floor_lp = -12.0f;
    std::vector<float> lp1;
    std::vector<float> lp_start;
    std::vector<float> lp2;
    std::vector<float> lp3;
    std::vector<float> lp4;

    void load(const std::string& path) {
        std::ifstream f(path, std::ios::binary);
        if (!f) throw std::runtime_error("Cannot open model: " + path);
        char magic[8];
        if (!f.read(magic, 8) || std::memcmp(magic, "LPNGM029", 8) != 0)
            throw std::runtime_error("Invalid LPNGM029 magic: " + path);
        uint32_t alpha = 0;
        f.read(reinterpret_cast<char*>(&alpha), 4);
        f.read(reinterpret_cast<char*>(&mean_lp), 4);
        f.read(reinterpret_cast<char*>(&std_lp), 4);
        f.read(reinterpret_cast<char*>(&floor_lp), 4);
        if (alpha != 29) throw std::runtime_error("Expected alpha=29");
        lp1.resize(A);
        lp_start.resize(A);
        lp2.resize(A2);
        lp3.resize(A3);
        lp4.resize(A4);
        f.read(reinterpret_cast<char*>(lp1.data()), A * sizeof(float));
        f.read(reinterpret_cast<char*>(lp_start.data()), A * sizeof(float));
        f.read(reinterpret_cast<char*>(lp2.data()), A2 * sizeof(float));
        f.read(reinterpret_cast<char*>(lp3.data()), A3 * sizeof(float));
        f.read(reinterpret_cast<char*>(lp4.data()), A4 * sizeof(float));
        if (!f) throw std::runtime_error("Truncated model: " + path);
    }

    inline double score_4gram_sum(const uint8_t* pt, int n) const {
        if (n <= 0) return 0.0;
        double s = lp1[pt[0]];
        if (n >= 2) s += lp2[pt[0] * A + pt[1]];
        if (n >= 3) s += lp3[(pt[0] * A + pt[1]) * A + pt[2]];
        if (n >= 4) {
            const float* p4 = lp4.data();
            int ctx = (pt[0] * A + pt[1]) * A + pt[2];
            for (int i = 3; i < n; ++i) {
                int c = pt[i];
                s += p4[ctx * A + c];
                ctx = (ctx % A2) * A + c;
            }
        }
        return s;
    }

    inline double score_bigram_sum(const uint8_t* pt, const uint8_t* flags, int n) const {
        if (n <= 0) return 0.0;
        const float* p2 = lp2.data();
        const float* ps = lp_start.data();
        double s = ps[pt[0]];
        for (int i = 1; i < n; ++i) {
            if (flags[i] & 1) s += ps[pt[i]];
            else s += p2[pt[i - 1] * A + pt[i]];
        }
        return s;
    }
};

struct LPWordDict {
    uint32_t cap = 0;
    uint32_t mask = 0;
    uint32_t count = 0;
    std::vector<uint64_t> keys;
    std::vector<float> vals;

    void load(const std::string& path) {
        std::ifstream f(path, std::ios::binary);
        if (!f) throw std::runtime_error("Cannot open dict: " + path);
        char magic[8];
        if (!f.read(magic, 8) || std::memcmp(magic, "LPDCT029", 8) != 0)
            throw std::runtime_error("Invalid LPDCT029 magic: " + path);
        f.read(reinterpret_cast<char*>(&cap), 4);
        f.read(reinterpret_cast<char*>(&count), 4);
        mask = cap - 1;
        keys.resize(cap);
        vals.resize(cap);
        f.read(reinterpret_cast<char*>(keys.data()), cap * sizeof(uint64_t));
        f.read(reinterpret_cast<char*>(vals.data()), cap * sizeof(float));
        if (!f) throw std::runtime_error("Truncated dict: " + path);
    }

    static inline uint64_t hash_word(const uint8_t* w, int len) {
        uint64_t h = 14695981039346656037ULL;
        h ^= static_cast<uint64_t>(len);
        h *= 1099511628211ULL;
        for (int i = 0; i < len; ++i) {
            h ^= static_cast<uint64_t>(w[i] + 1);
            h *= 1099511628211ULL;
        }
        return h == 0 ? 1ULL : h;
    }

    inline float lookup(const uint8_t* w, int len) const {
        if (len <= 0 || len > 16) return 0.0f;
        uint64_t h = hash_word(w, len);
        uint32_t slot = static_cast<uint32_t>(h) & mask;
        while (true) {
            uint64_t k = keys[slot];
            if (k == h) return vals[slot];
            if (k == 0) return 0.0f;
            slot = (slot + 1) & mask;
        }
    }
};

struct ScoreDetail {
    double combined = -1e9;     // per-rune combined score: avg_4gram + 0.35 * word_bonus_per_rune
    double avg_4gram = -1e9;
    double word_hit_rate = 0.0; // fraction of words found in dictionary
    double word_bonus_per_rune = 0.0;
};

static inline ScoreDetail score_plaintext(
    const uint8_t* pt,
    int n,
    const std::vector<WordSpan>& words,
    const LPNgramModel& ngm,
    const LPWordDict& dict,
    double dict_weight = 0.35
) {
    ScoreDetail sd;
    if (n <= 0) return sd;
    sd.avg_4gram = ngm.score_4gram_sum(pt, n) / static_cast<double>(n);
    int hits = 0;
    double bonus = 0.0;
    int nw = static_cast<int>(words.size());
    for (int i = 0; i < nw; ++i) {
        int s = words[i].start;
        int l = words[i].len;
        if (s + l > n) break;
        float b = dict.lookup(pt + s, l);
        if (b > 0.0f) {
            ++hits;
            bonus += static_cast<double>(b);
        }
    }
    sd.word_hit_rate = nw > 0 ? static_cast<double>(hits) / static_cast<double>(nw) : 0.0;
    sd.word_bonus_per_rune = bonus / static_cast<double>(n);
    sd.combined = sd.avg_4gram + dict_weight * sd.word_bonus_per_rune;
    return sd;
}

static inline std::string format_latin(const uint8_t* pt, const uint8_t* flags, int n, int max_chars = 240) {
    std::string out;
    out.reserve(static_cast<size_t>(std::min(n * 2, max_chars + 16)));
    for (int i = 0; i < n; ++i) {
        if (i > 0 && (flags[i] & 1)) out.push_back(' ');
        out.append(LATIN[pt[i]]);
        if (static_cast<int>(out.size()) >= max_chars) break;
    }
    return out;
}

static inline std::vector<LPTarget> load_targets(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    if (!f) throw std::runtime_error("Cannot open targets: " + path);
    char magic[8];
    if (!f.read(magic, 8) || std::memcmp(magic, "LPDAT029", 8) != 0)
        throw std::runtime_error("Invalid LPDAT029 magic: " + path);
    uint32_t count = 0;
    f.read(reinterpret_cast<char*>(&count), 4);
    std::vector<LPTarget> out;
    out.reserve(count);
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t id_len = 0, n_runes = 0;
        uint8_t solved = 0;
        f.read(reinterpret_cast<char*>(&id_len), 4);
        f.read(reinterpret_cast<char*>(&solved), 1);
        f.read(reinterpret_cast<char*>(&n_runes), 4);
        LPTarget t;
        t.id.resize(id_len);
        f.read(t.id.data(), id_len);
        t.is_solved = (solved != 0);
        t.runes.resize(n_runes);
        t.flags.resize(n_runes);
        f.read(reinterpret_cast<char*>(t.runes.data()), n_runes);
        f.read(reinterpret_cast<char*>(t.flags.data()), n_runes);
        t.build_spans();
        out.push_back(std::move(t));
    }
    if (!f) throw std::runtime_error("Truncated targets: " + path);
    return out;
}

static inline std::vector<std::vector<uint8_t>> load_keywords(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    if (!f) throw std::runtime_error("Cannot open keywords: " + path);
    char magic[8];
    if (!f.read(magic, 8) || std::memcmp(magic, "LPKWD029", 8) != 0)
        throw std::runtime_error("Invalid LPKWD029 magic: " + path);
    uint32_t count = 0;
    f.read(reinterpret_cast<char*>(&count), 4);
    std::vector<std::vector<uint8_t>> out;
    out.reserve(count);
    for (uint32_t i = 0; i < count; ++i) {
        uint8_t len = 0;
        f.read(reinterpret_cast<char*>(&len), 1);
        std::vector<uint8_t> kw(len);
        f.read(reinterpret_cast<char*>(kw.data()), len);
        out.push_back(std::move(kw));
    }
    return out;
}

struct RunningKeyStream {
    std::string name;
    std::vector<uint8_t> runes;
    std::vector<uint32_t> word_starts;
};

static inline std::vector<RunningKeyStream> load_running_keys(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    if (!f) throw std::runtime_error("Cannot open running keys: " + path);
    char magic[8];
    if (!f.read(magic, 8) || std::memcmp(magic, "LPRKY029", 8) != 0)
        throw std::runtime_error("Invalid LPRKY029 magic: " + path);
    uint32_t count = 0;
    f.read(reinterpret_cast<char*>(&count), 4);
    std::vector<RunningKeyStream> out;
    out.reserve(count);
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t nlen = 0, rlen = 0, wlen = 0;
        f.read(reinterpret_cast<char*>(&nlen), 4);
        f.read(reinterpret_cast<char*>(&rlen), 4);
        f.read(reinterpret_cast<char*>(&wlen), 4);
        RunningKeyStream s;
        s.name.resize(nlen);
        f.read(s.name.data(), nlen);
        s.runes.resize(rlen);
        f.read(reinterpret_cast<char*>(s.runes.data()), rlen);
        s.word_starts.resize(wlen);
        f.read(reinterpret_cast<char*>(s.word_starts.data()), wlen * sizeof(uint32_t));
        out.push_back(std::move(s));
    }
    return out;
}

static inline std::vector<int> first_n_primes(int n) {
    std::vector<int> ps;
    ps.reserve(n);
    int x = 2;
    while (static_cast<int>(ps.size()) < n) {
        bool ok = true;
        for (int p : ps) {
            if (p * p > x) break;
            if (x % p == 0) { ok = false; break; }
        }
        if (ok) ps.push_back(x);
        ++x;
    }
    return ps;
}

// Fast exact Viterbi DP for plaintext-side interrupt-rune skips!
// Decodes ct[0..n-1] against keystream key_fn(ki) with interrupt rune int_rune in [0..28].
// mode_op: 0 => pt = (ct - k) mod 29; 1 => pt = (ct + k) mod 29; 2 => pt = (k - ct) mod 29 (Beaufort).
// Scratch workspace can be reused across calls for zero heap allocations in hot loops!
struct DPScratch {
    std::vector<float> dp_norm, dp_skip, ndp_norm, ndp_skip;
    std::vector<uint8_t> pt_norm;
    std::vector<uint8_t> back_type; // bit0: prev_was_skip (for norm), bit1: prev_was_skip (for skip)
    std::vector<int> int_positions;
};

template <typename KeyFn>
inline double dp_decode_pt_interrupt(
    const uint8_t* ct,
    const uint8_t* flags,
    int n,
    KeyFn&& key_fn,
    const LPNgramModel& ngm,
    int int_rune,
    int max_skips,
    int mode_op,
    uint8_t* out_pt,
    DPScratch& sc,
    uint8_t* out_skip_mask = nullptr
) {
    if (n <= 0) return -1e9;
    const float NEG = -1e30f;
    const float* p2 = ngm.lp2.data();
    const float* ps = ngm.lp_start.data();

    // Count actual ct == int_rune occurrences up to max_skips
    int max_s = 0;
    for (int i = 0; i < n; ++i) {
        if (ct[i] == int_rune) ++max_s;
    }
    int S = std::min(max_s, max_skips);
    int stride = S + 1;

    sc.dp_norm.assign(stride, NEG);
    sc.dp_skip.assign(stride, NEG);
    sc.ndp_norm.assign(stride, NEG);
    sc.ndp_skip.assign(stride, NEG);
    sc.pt_norm.assign(static_cast<size_t>(n) * stride, 0);
    sc.back_type.assign(static_cast<size_t>(n) * stride, 0);

    auto apply_op = [&](uint8_t c, uint8_t k) -> uint8_t {
        if (mode_op == 0) return sub29(c, k);
        if (mode_op == 1) return add29(c, k);
        return sub29(k, c);
    };

    int cur_max_s = 0;
    // i = 0
    {
        uint8_t k0 = key_fn(0);
        uint8_t p0 = apply_op(ct[0], k0);
        sc.pt_norm[0] = p0;
        sc.dp_norm[0] = ps[p0];
        if (ct[0] == int_rune && S >= 1) {
            sc.dp_skip[1] = ps[int_rune];
            cur_max_s = 1;
        }
    }

    for (int i = 1; i < n; ++i) {
        uint8_t ci = ct[i];
        bool wb = (flags[i] & 1) != 0;
        bool is_int = (ci == int_rune);
        int next_max_s = is_int ? std::min(cur_max_s + 1, S) : cur_max_s;

        uint8_t* pt_row = sc.pt_norm.data() + static_cast<size_t>(i) * stride;
        const uint8_t* prev_pt_row = sc.pt_norm.data() + static_cast<size_t>(i - 1) * stride;
        uint8_t* bt_row = sc.back_type.data() + static_cast<size_t>(i) * stride;

        for (int s = 0; s <= next_max_s; ++s) {
            sc.ndp_norm[s] = NEG;
            sc.ndp_skip[s] = NEG;
            bt_row[s] = 0;
        }

        for (int s = 0; s <= cur_max_s; ++s) {
            float vn = sc.dp_norm[s];
            float vs = sc.dp_skip[s];
            if (vn <= NEG * 0.5f && vs <= NEG * 0.5f) continue;

            // Transition 1: normal decrypt at skips = s using key[i - s]
            uint8_t k = key_fn(i - s);
            uint8_t pt = apply_op(ci, k);
            pt_row[s] = pt;
            float best_v = NEG;
            uint8_t prev_was_skip = 0;
            if (vn > NEG * 0.5f) {
                float add = wb ? ps[pt] : p2[prev_pt_row[s] * A + pt];
                best_v = vn + add;
            }
            if (vs > NEG * 0.5f) {
                float add = wb ? ps[pt] : p2[int_rune * A + pt];
                float cand = vs + add;
                if (cand > best_v) {
                    best_v = cand;
                    prev_was_skip = 1;
                }
            }
            sc.ndp_norm[s] = best_v;
            bt_row[s] |= prev_was_skip;

            // Transition 2: interrupt skip if ci == int_rune
            if (is_int && s + 1 <= S) {
                uint8_t pt2 = static_cast<uint8_t>(int_rune);
                float best2 = NEG;
                uint8_t pws2 = 0;
                if (vn > NEG * 0.5f) {
                    float add = wb ? ps[pt2] : p2[prev_pt_row[s] * A + pt2];
                    best2 = vn + add;
                }
                if (vs > NEG * 0.5f) {
                    float add = wb ? ps[pt2] : p2[int_rune * A + pt2];
                    float cand = vs + add;
                    if (cand > best2) {
                        best2 = cand;
                        pws2 = 1;
                    }
                }
                sc.ndp_skip[s + 1] = best2;
                bt_row[s + 1] |= static_cast<uint8_t>(pws2 << 1);
            }
        }
        std::swap(sc.dp_norm, sc.ndp_norm);
        std::swap(sc.dp_skip, sc.ndp_skip);
        cur_max_s = next_max_s;
    }

    float best_final = NEG;
    int best_s = 0;
    bool cur_is_skip = false;
    for (int s = 0; s <= cur_max_s; ++s) {
        if (sc.dp_norm[s] > best_final) {
            best_final = sc.dp_norm[s];
            best_s = s;
            cur_is_skip = false;
        }
        if (sc.dp_skip[s] > best_final) {
            best_final = sc.dp_skip[s];
            best_s = s;
            cur_is_skip = true;
        }
    }

    // Backtrack
    int s = best_s;
    for (int i = n - 1; i >= 0; --i) {
        uint8_t bt = sc.back_type[static_cast<size_t>(i) * stride + s];
        if (out_skip_mask) out_skip_mask[i] = cur_is_skip ? 1 : 0;
        if (cur_is_skip) {
            out_pt[i] = static_cast<uint8_t>(int_rune);
            bool prev_skip = ((bt >> 1) & 1) != 0;
            --s;
            cur_is_skip = prev_skip;
        } else {
            out_pt[i] = sc.pt_norm[static_cast<size_t>(i) * stride + s];
            bool prev_skip = (bt & 1) != 0;
            cur_is_skip = prev_skip;
        }
    }
    return static_cast<double>(best_final) / static_cast<double>(n);
}

// Fast exact structure-preserving null generator (preserves exact word lengths & word-dot boundaries!)
// Optional preserve_doublet_deficit: if true, matches LP2's ~0.66% doublet rate via rejection sampling!
static inline LPTarget make_structure_preserving_null(const LPTarget& orig, uint64_t seed, bool match_doublet_rate = true) {
    LPTarget nul = orig;
    nul.id = orig.id + "_NULL_" + std::to_string(seed);
    Xoshiro256ss rng(seed);
    int n = static_cast<int>(orig.runes.size());
    if (match_doublet_rate) {
        // Generate uniform random 29-rune sequence with soft no-repeat matching observed doublet rate (~0.664%)
        // keeping exact same word_starts / flags / word lengths!
        for (int i = 0; i < n; ++i) {
            uint8_t r = static_cast<uint8_t>(rng.uniform_int(29));
            if (i > 0 && r == nul.runes[i - 1]) {
                // Keep with probability 0.193 (~0.664% / 3.448%)
                if (rng.uniform01() > 0.193) {
                    r = static_cast<uint8_t>((r + 1 + rng.uniform_int(28)) % 29);
                }
            }
            nul.runes[i] = r;
        }
    } else {
        // Exact Fisher-Yates permutation of the ciphertext runes preserving all word boundaries!
        for (int i = n - 1; i > 0; --i) {
            int j = rng.uniform_int(i + 1);
            std::swap(nul.runes[i], nul.runes[j]);
        }
    }
    return nul;
}

} // namespace lp
