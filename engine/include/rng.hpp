#pragma once

#include <cstdint>

namespace cf {

// Deterministic xoshiro256** PRNG seeded via splitmix64.
class Rng {
public:
    explicit Rng(uint64_t seed = 0x9E3779B97F4A7C15ULL) { reseed(seed); }

    void reseed(uint64_t seed) {
        uint64_t z = seed;
        for (int i = 0; i < 4; ++i) {
            z += 0x9E3779B97F4A7C15ULL;
            uint64_t x = z;
            x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
            x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
            s_[i] = x ^ (x >> 31);
        }
        if ((s_[0] | s_[1] | s_[2] | s_[3]) == 0) {
            s_[0] = 1;
        }
    }

    inline uint64_t next_u64() {
        const uint64_t result = rotl(s_[1] * 5ULL, 7) * 9ULL;
        const uint64_t t = s_[1] << 17;
        s_[2] ^= s_[0];
        s_[3] ^= s_[1];
        s_[1] ^= s_[2];
        s_[0] ^= s_[3];
        s_[2] ^= t;
        s_[3] = rotl(s_[3], 45);
        return result;
    }

    inline uint32_t next_u32() { return static_cast<uint32_t>(next_u64() >> 32); }

    // Lemire's fast unbiased bounded integer in [0, bound).
    inline uint32_t uniform_u32(uint32_t bound) {
        if (bound <= 1) return 0;
        uint64_t x = next_u32();
        uint64_t m = x * static_cast<uint64_t>(bound);
        uint32_t l = static_cast<uint32_t>(m);
        if (l < bound) {
            uint32_t t = (-bound) % bound;
            while (l < t) {
                x = next_u32();
                m = x * static_cast<uint64_t>(bound);
                l = static_cast<uint32_t>(m);
            }
        }
        return static_cast<uint32_t>(m >> 32);
    }

    inline int uniform_int(int bound) {
        return bound <= 1 ? 0 : static_cast<int>(uniform_u32(static_cast<uint32_t>(bound)));
    }

    // Uniform double in [0.0, 1.0).
    inline double uniform_f64() {
        return static_cast<double>(next_u64() >> 11) * (1.0 / 9007199254740992.0);
    }

    inline float uniform_f32() {
        return static_cast<float>(next_u32() >> 8) * (1.0f / 16777216.0f);
    }

private:
    static inline uint64_t rotl(const uint64_t x, int k) {
        return (x << k) | (x >> (64 - k));
    }

    uint64_t s_[4]{};
};

} // namespace cf
