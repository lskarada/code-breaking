#pragma once

#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace cf {

static constexpr int8_t PT_GAP = -1;
static constexpr int8_t PT_NULL = -2;

struct NgramModel {
    uint32_t alpha_size = 26;
    uint32_t flags = 0;
    std::string lang;
    float mean_char_lp = -2.2f;
    float std_char_lp = 0.2f;
    float floor_lp = -12.0f;

    int A = 26;
    int A2 = 676;
    int A3 = 17576;

    std::vector<float> lp1;
    std::vector<float> lp2;
    std::vector<float> lp3;
    std::vector<float> lp4;

    void load(const std::string& path) {
        std::ifstream f(path, std::ios::binary);
        if (!f) throw std::runtime_error("Failed to open n-gram model: " + path);

        char header[64];
        if (!f.read(header, 64)) {
            throw std::runtime_error("Truncated n-gram header: " + path);
        }
        if (std::memcmp(header, "CFNGM001", 8) != 0) {
            throw std::runtime_error("Invalid n-gram magic in: " + path);
        }

        uint32_t version = 0;
        std::memcpy(&version, header + 8, 4);
        std::memcpy(&alpha_size, header + 12, 4);
        std::memcpy(&flags, header + 16, 4);
        if (version != 1 || (alpha_size != 25 && alpha_size != 26 && alpha_size != 27)) {
            throw std::runtime_error("Unsupported n-gram version/alphabet in: " + path);
        }
        char lang_buf[17];
        std::memcpy(lang_buf, header + 20, 16);
        lang_buf[16] = '\0';
        lang = std::string(lang_buf);

        std::memcpy(&mean_char_lp, header + 36, 4);
        std::memcpy(&std_char_lp, header + 40, 4);
        std::memcpy(&floor_lp, header + 44, 4);

        A = static_cast<int>(alpha_size);
        A2 = A * A;
        A3 = A2 * A;
        size_t A4 = static_cast<size_t>(A3) * static_cast<size_t>(A);

        lp1.resize(static_cast<size_t>(A));
        lp2.resize(static_cast<size_t>(A2));
        lp3.resize(static_cast<size_t>(A3));
        lp4.resize(A4);

        auto read_vec = [&](std::vector<float>& v) {
            if (!f.read(reinterpret_cast<char*>(v.data()),
                        static_cast<std::streamsize>(v.size() * sizeof(float)))) {
                throw std::runtime_error("Truncated n-gram payload in: " + path);
            }
        };
        read_vec(lp1);
        read_vec(lp2);
        read_vec(lp3);
        read_vec(lp4);
    }

    inline char idx_to_char(int idx) const {
        if (idx == PT_GAP) return '|';
        if (idx == PT_NULL) return '_';
        if (idx < 0 || idx >= A) return '?';
        if (A == 25) {
            // 0..8 -> A..I, 9..24 -> K..Z
            return static_cast<char>('A' + (idx >= 9 ? idx + 1 : idx));
        }
        if (idx == 26) return ' ';
        return static_cast<char>('A' + idx);
    }

    inline int char_to_idx(char c) const {
        if (c == ' ' && A == 27) return 26;
        if (c >= 'a' && c <= 'z') c = static_cast<char>(c - 'a' + 'A');
        if (c < 'A' || c > 'Z') return -1;
        if (A == 25) {
            if (c == 'J') c = 'I';
            int idx = c - 'A';
            if (idx > 9) --idx;
            return idx;
        }
        return c - 'A';
    }

    // Exact conditional log-prob contribution at index j of a stream containing [0..A-1] or PT_GAP (< 0).
    // Returns 0.0f if stream[j] < 0.
    inline float term_at(const int8_t* stream, int j) const {
        const int c0 = stream[j];
        if (c0 < 0) return 0.0f;
        if (j >= 1) {
            const int c1 = stream[j - 1];
            if (c1 >= 0) {
                if (j >= 2) {
                    const int c2 = stream[j - 2];
                    if (c2 >= 0) {
                        if (j >= 3) {
                            const int c3 = stream[j - 3];
                            if (c3 >= 0) {
                                return lp4[((c3 * A + c2) * A + c1) * A + c0];
                            }
                        }
                        return lp3[(c2 * A + c1) * A + c0];
                    }
                }
                return lp2[c1 * A + c0];
            }
        }
        return lp1[c0];
    }

    // Fast exact full-sequence score supporting PT_GAP (<0) sentinels.
    double score_full(const int8_t* stream, int len) const {
        double total = 0.0;
        const float* p1 = lp1.data();
        const float* p2 = lp2.data();
        const float* p3 = lp3.data();
        const float* p4 = lp4.data();
        const int a = A;
        const int a2 = A2;
        const int a3 = A3;

        int run = 0;
        int ctx = 0; // rolling base-A index of previous up to 3 chars
        for (int i = 0; i < len; ++i) {
            const int c = stream[i];
            if (c < 0) {
                run = 0;
                ctx = 0;
                continue;
            }
            if (run >= 3) {
                total += p4[ctx * a + c];
                ctx = (ctx % a2) * a + c;
            } else if (run == 2) {
                total += p3[ctx * a + c];
                ctx = ctx * a + c;
                run = 3;
            } else if (run == 1) {
                total += p2[ctx * a + c];
                ctx = ctx * a + c;
                run = 2;
            } else {
                total += p1[c];
                ctx = c;
                run = 1;
            }
        }
        (void)a3;
        return total;
    }

    // Ultra-fast branchless score when stream is guaranteed gap-free (all entries in [0..A-1]).
    double score_contiguous_bigram(const int8_t* stream, int len) const {
        if (len <= 0) return 0.0;
        const float* p1 = lp1.data();
        const float* p2 = lp2.data();
        const int a = A;
        double total = p1[stream[0]];
        int prev = stream[0];
        for (int i = 1; i < len; ++i) {
            int c = stream[i];
            total += p2[prev * a + c];
            prev = c;
        }
        return total;
    }

    double score_contiguous_trigram(const int8_t* stream, int len) const {
        if (len <= 0) return 0.0;
        const float* p1 = lp1.data();
        const float* p2 = lp2.data();
        const float* p3 = lp3.data();
        const int a = A;
        double total = p1[stream[0]];
        if (len == 1) return total;
        int c0 = stream[0], c1 = stream[1];
        total += p2[c0 * a + c1];
        for (int i = 2; i < len; ++i) {
            int c2 = stream[i];
            total += p3[(c0 * a + c1) * a + c2];
            c0 = c1;
            c1 = c2;
        }
        return total;
    }

    double score_contiguous(const int8_t* stream, int len) const {
        if (len <= 0) return 0.0;
        const float* p1 = lp1.data();
        const float* p2 = lp2.data();
        const float* p3 = lp3.data();
        const float* p4 = lp4.data();
        const int a = A;
        const int a2 = A2;

        double total = p1[stream[0]];
        if (len == 1) return total;
        int c0 = stream[0], c1 = stream[1];
        total += p2[c0 * a + c1];
        if (len == 2) return total;
        int c2 = stream[2];
        int ctx = (c0 * a + c1) * a + c2;
        total += p3[ctx];
        for (int i = 3; i < len; ++i) {
            int c = stream[i];
            total += p4[ctx * a + c];
            ctx = (ctx - (ctx / a2) * a2) * a + c;
        }
        return total;
    }

    // Per-position log-prob anomaly residual: term_at(j) - mean_char_lp.
    std::vector<float> residuals(const int8_t* stream, int len) const {
        std::vector<float> res(static_cast<size_t>(len), 0.0f);
        for (int i = 0; i < len; ++i) {
            if (stream[i] >= 0) {
                res[static_cast<size_t>(i)] = term_at(stream, i) - mean_char_lp;
            }
        }
        return res;
    }

    std::string decode_string(const int8_t* stream, int len, bool omit_nulls = true) const {
        std::string out;
        out.reserve(static_cast<size_t>(len));
        for (int i = 0; i < len; ++i) {
            if (omit_nulls && stream[i] == PT_NULL) continue;
            out.push_back(idx_to_char(stream[i]));
        }
        return out;
    }
};

} // namespace cf
