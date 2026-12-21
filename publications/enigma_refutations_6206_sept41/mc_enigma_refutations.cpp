// Wave-7 Loop 2 (v2 — Gate-5 Remediated): 100,000-Trial Exact Monte Carlo Refutation Engine
// Models (4 x 100,000 = 400,000 authentic Enigma encryptions per target family):
//   1) Wehrmacht Enigma I  (Rotors I-V, UKW-B/C, 10 steckers)
//   2) Kriegsmarine Enigma M3 (Rotors I-VIII, UKW-B/C, double-notch VI-VIII, 10 steckers)
//   3) Kriegsmarine Enigma M4 (Beta/Gamma + Thin UKW-B/C + Rotors I-VIII, 10 steckers)
//   4) Abwehr Enigma-G (G-312 authentic wirings, QWERTZ ETW, multi-notch gear stepping, rotatable UKW-G, 0 steckers)
// Targets:
//   A) Himmler #6206 (10.01.1945 KR-Blitz) across 6 reading variants, strictly on enciphered fields:
//      - Primary: body_92 (92 ciphertext body letters, 91 transitions; strips unenciphered HIQ and HITLU)
//      - Secondary: enc_95 (3 enciphered indicator letters RST + 92 body letters; 93 strictly within-field transitions, NO cross-field step)
//   B) Sept 29-30, 1941 "Ultimate Enigma Challenge" (#6229 BYQMZ, #6230 FKQLZ, #6231 XFEDT, + QTXMA)
//      testing 0-mod-5 phase-locked within-5-group refractory repeat deficit + exact block-convolution + same-vs-cross lag 1..4
//   C) Batch C *3 (7 messages, N=577 letters, 568 contiguous transitions preserving 2 blank grid boxes in BCSSF)
//      testing J==0 + adjacent-alphabetical runs
// Compile: clang++ -O3 -std=c++20 -pthread mc_enigma_refutations.cpp -o mc_enigma_refutations

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <thread>
#include <vector>

struct Rotor {
    uint8_t fwd[26];
    uint8_t inv[26];
    uint32_t notch_mask; // bitmask of positions p where stepping occurs when rotor is at p
};

static Rotor make_rotor(const char* wiring, const char* notches) {
    Rotor r{};
    for (int i = 0; i < 26; ++i) {
        uint8_t v = uint8_t(wiring[i] - 'A');
        r.fwd[i] = v;
        r.inv[v] = uint8_t(i);
    }
    r.notch_mask = 0;
    for (const char* p = notches; *p; ++p) {
        r.notch_mask |= (1u << (*p - 'A'));
    }
    return r;
}

static std::array<uint8_t, 26> make_perm(const char* w) {
    std::array<uint8_t, 26> a{};
    for (int i = 0; i < 26; ++i) a[i] = uint8_t(w[i] - 'A');
    return a;
}

// Historical authentic wirings (Crypto Museum / Bletchley Park verified)
static const Rotor R_I    = make_rotor("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q");
static const Rotor R_II   = make_rotor("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E");
static const Rotor R_III  = make_rotor("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V");
static const Rotor R_IV   = make_rotor("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J");
static const Rotor R_V    = make_rotor("VZBRGITYUPSDNHLXAWMJQOFECK", "Z");
static const Rotor R_VI   = make_rotor("JPGVOUMFYQBENHZRDKASXLICTW", "ZM");
static const Rotor R_VII  = make_rotor("NZJHGRCXMYSWBOUFAIVLPEKQDT", "ZM");
static const Rotor R_VIII = make_rotor("FKQHTLXOCBJSPDZRAMEWNIUYGV", "ZM");
static const Rotor R_BETA = make_rotor("LEYJVCNIXWPBQMDRTAKZGFUHOS", "");
static const Rotor R_GAMMA= make_rotor("FSOKANUERHMBTIYCWLQPZXVGJD", "");

// Authentic Abwehr Enigma-G (G-312) wirings, multi-notches, UKW-G, and QWERTZ Entry Wheel (ETW)
static const Rotor RG_I   = make_rotor("DMTWSILRUYQNKFEJCAZBPGXOHV", "SUVWZABCEFGIKLOPQ");
static const Rotor RG_II  = make_rotor("HQZGPJTMOBLNCIFDYAWVEUSRKX", "STVYZACDFGHKMNQ");
static const Rotor RG_III = make_rotor("UQNTLSZFMREHDPXKIBVYGJCWOA", "UWXAEFHKMNR");
static const auto UKW_G312 = make_perm("RULQMZJSYGOCETKWDAHNBXPVIF");
// QWERTZ ETW: contact i (0..25) connects to keyboard key QWERTZ[i]; so keyboard key c enters contact inv(c)
static const Rotor ETW_QWERTZ = make_rotor("QWERTZUIOASDFGHJKPYXCVBNML", "");

static const auto UKW_B      = make_perm("YRUHQSLDPXNGOKMIEBFZCWVJAT");
static const auto UKW_C      = make_perm("FVPJIAOYEDRZXWGCTKUQSBNMHL");
static const auto UKW_B_THIN = make_perm("ENKQAUYWJICOPBLMDXZVFTHRGS");
static const auto UKW_C_THIN = make_perm("RDOBJNTKVEHMLFCWZAXGYIPSUQ");

static const Rotor M3_ROTORS[8] = {R_I, R_II, R_III, R_IV, R_V, R_VI, R_VII, R_VIII};
static const Rotor M4_FOURTH[2] = {R_BETA, R_GAMMA};
static const Rotor G_ROTORS[3]  = {RG_I, RG_II, RG_III};

enum MachineModel { MODEL_ENIGMA_I = 0, MODEL_M3 = 1, MODEL_M4 = 2, MODEL_ENIGMA_G312 = 3 };
static const char* MODEL_NAMES[4] = {"Enigma_I", "Enigma_M3", "Enigma_M4", "Enigma_G312"};

// Realistic Wehrmacht German military plaintext pool (913 chars from 1941-1945 Wehrmacht prose)
static const std::string GERMAN_PT_POOL =
    "OBERBEFEHLSHABEROBERRHEINANOBERKOMMANDODERWEHRMACHTABTEILUNGPERSONALAMTMELDUNGUEBEROFFIZIERSTELLENBESETZUNG"
    "BEIHEERESGRUPPENORDXFEINDLICHEPANZERKRAEFTEIMRAUMSUDWESTLICHLENINGRADFESTGESTELLTXEIGENEVERBAENDEHALTEN"
    "STELLUNGENTROTZSTARKENARTILLERIEFEUERSXNACHSCHUBANMUNITIONUNDTREIBSTOFFDRINGENDERFORDERLICHXWETTERLAGE"
    "KLARUNDKALTXSTRASSENZUSTANDVEREISTXNACHRICHTENVERBINDUNGAUFRECHTERHALTENXKOMMANDIERENDERGENERALMELDE"
    "ABENDSUEBERLAGEBEIINFANTERIEDIVISIONXAUFKLAERUNGSFLIEGERMELDENKOLONNENBEWEGUNGENAUFROLLBAHNRICHTUNGOST"
    "XVERSORGUNGSZUGTRIFFTUMNULLSECHSUHRAMBAHNHOFEINXGEHEIMEKOMMANDOSACHEXNURDUERCHOFFIZIERZUEFFNENXBLITZ"
    "FERNSCHREIBENANOBERKOMMANDODERWEHRMACHTXFUEHRERHAUPTQUARTIERXKRIEGSTAGEBUCHNUMMERDREIHUNDERTACHTZIG"
    "XSTABSOFFIZIEREZURBESPRECHUNGBEFOHLENXVERLUSTEGERINGXMORALDERTRUPPEGUTXGEGENANGRIFFFUERMORGENFRUEH"
    "GEPLANTXLUFTWAFFEUNTERSTUETZTEINSATZMITKAMPFFLUGZEUGENXFUNKVERKEHRAUFWELLEVIERHUNDERTZWANZIGUEBERWACHT";

struct Metrics {
    int diff_p1 = 0;      // c[i+1] - c[i] == +1 (standard 26-letter alphabet)
    int adj1 = 0;         // |c[i+1] - c[i]| == 1
    int adj2 = 0;         // 1 <= |c[i+1] - c[i]| <= 2
    int max_run = 1;      // longest consecutive +1 or -1 alphabetical run
    int j_zero = 0;       // 1 if letter 'J' (index 9) absent
    int within5_rep = 0;  // pairs within same 5-char block (0 mod 5) with c[i]==c[j]
    int within5_pairs = 0;
    int lag14_rep = 0;    // pairs at distance 1..4 anywhere with c[i]==c[j]
    int lag14_pairs = 0;
    int adj1_no_j = 0;    // |pos25(a)-pos25(b)| == 1 in 25-letter no-J alphabet
};

static inline int pos25(uint8_t c) {
    if (c == 9) return -100;
    return (c < 9) ? int(c) : int(c) - 1;
}

static Metrics compute_metrics(const uint8_t* a, int n) {
    Metrics m{};
    int cur_up = 1, cur_dn = 1;
    bool has_j = false;
    for (int i = 0; i < n; ++i) {
        if (a[i] == 9) has_j = true;
        if (i + 1 < n) {
            int d = int(a[i + 1]) - int(a[i]);
            if (d == 1) { m.diff_p1++; cur_up++; } else { cur_up = 1; }
            if (d == -1) { cur_dn++; } else { cur_dn = 1; }
            if (cur_up > m.max_run) m.max_run = cur_up;
            if (cur_dn > m.max_run) m.max_run = cur_dn;
            if (d == 1 || d == -1) m.adj1++;
            if (std::abs(d) >= 1 && std::abs(d) <= 2) m.adj2++;
            int p0 = pos25(a[i]), p1 = pos25(a[i + 1]);
            if (p0 >= 0 && p1 >= 0 && std::abs(p1 - p0) == 1) m.adj1_no_j++;
        }
    }
    m.j_zero = has_j ? 0 : 1;
    for (int b = 0; b + 5 <= n; b += 5) {
        for (int i = 0; i < 5; ++i) {
            for (int j = i + 1; j < 5; ++j) {
                m.within5_pairs++;
                if (a[b + i] == a[b + j]) m.within5_rep++;
            }
        }
    }
    for (int lag = 1; lag <= 4; ++lag) {
        for (int i = 0; i + lag < n; ++i) {
            m.lag14_pairs++;
            if (a[i] == a[i + lag]) m.lag14_rep++;
        }
    }
    return m;
}

// Compute contiguous-pair metrics on a string that may contain '-' for blank grid boxes
struct RawAdjMetrics {
    int letters = 0;
    int pairs = 0;
    int j_count = 0;
    int adj1 = 0;
    int adj1_25 = 0;
    int diff_p1 = 0;
};

static RawAdjMetrics compute_raw_adj_metrics(const std::string& raw) {
    RawAdjMetrics r{};
    int prev = -1;
    for (char ch : raw) {
        if (ch >= 'A' && ch <= 'Z') {
            int cur = ch - 'A';
            r.letters++;
            if (cur == 9) r.j_count++;
            if (prev >= 0) {
                r.pairs++;
                int d = cur - prev;
                if (d == 1) r.diff_p1++;
                if (d == 1 || d == -1) r.adj1++;
                int p0 = pos25(uint8_t(prev)), p1 = pos25(uint8_t(cur));
                if (p0 >= 0 && p1 >= 0 && std::abs(p1 - p0) == 1) r.adj1_25++;
            }
            prev = cur;
        } else {
            prev = -1; // blank box breaks adjacency
        }
    }
    return r;
}

static std::vector<uint8_t> str_to_u8(const std::string& s) {
    std::vector<uint8_t> v;
    for (char c : s) {
        if (c >= 'A' && c <= 'Z') v.push_back(uint8_t(c - 'A'));
        else if (c >= 'a' && c <= 'z') v.push_back(uint8_t(c - 'a'));
    }
    return v;
}

// Deterministic single-message Enigma I/M3/M4/G312 kernels (also used by historical vector self-test)
static void run_enigma_m3(const Rotor& rl, const Rotor& rm, const Rotor& rr,
                          const std::array<uint8_t, 26>& ukw, const uint8_t plug[26],
                          int pl, int pm, int pr, int gl, int gm, int gr,
                          const uint8_t* pt, uint8_t* ct, int n) {
    for (int i = 0; i < n; ++i) {
        bool sm = ((rr.notch_mask >> pr) & 1u) || ((rm.notch_mask >> pm) & 1u);
        bool sl = ((rm.notch_mask >> pm) & 1u);
        pr = (pr + 1) % 26;
        if (sm) pm = (pm + 1) % 26;
        if (sl) pl = (pl + 1) % 26;
        int ol = (pl - gl + 26) % 26, om = (pm - gm + 26) % 26, orr = (pr - gr + 26) % 26;
        uint8_t c = plug[pt[i]];
        c = (rr.fwd[(c + orr) % 26] + 26 - orr) % 26;
        c = (rm.fwd[(c + om) % 26] + 26 - om) % 26;
        c = (rl.fwd[(c + ol) % 26] + 26 - ol) % 26;
        c = ukw[c];
        c = (rl.inv[(c + ol) % 26] + 26 - ol) % 26;
        c = (rm.inv[(c + om) % 26] + 26 - om) % 26;
        c = (rr.inv[(c + orr) % 26] + 26 - orr) % 26;
        ct[i] = plug[c];
    }
}

static void run_enigma_m4(const Rotor& r4, const Rotor& rl, const Rotor& rm, const Rotor& rr,
                          const std::array<uint8_t, 26>& ukw, const uint8_t plug[26],
                          int p4, int pl, int pm, int pr, int g4, int gl, int gm, int gr,
                          const uint8_t* pt, uint8_t* ct, int n) {
    int o4 = (p4 - g4 + 26) % 26;
    for (int i = 0; i < n; ++i) {
        bool sm = ((rr.notch_mask >> pr) & 1u) || ((rm.notch_mask >> pm) & 1u);
        bool sl = ((rm.notch_mask >> pm) & 1u);
        pr = (pr + 1) % 26;
        if (sm) pm = (pm + 1) % 26;
        if (sl) pl = (pl + 1) % 26;
        int ol = (pl - gl + 26) % 26, om = (pm - gm + 26) % 26, orr = (pr - gr + 26) % 26;
        uint8_t c = plug[pt[i]];
        c = (rr.fwd[(c + orr) % 26] + 26 - orr) % 26;
        c = (rm.fwd[(c + om) % 26] + 26 - om) % 26;
        c = (rl.fwd[(c + ol) % 26] + 26 - ol) % 26;
        c = (r4.fwd[(c + o4) % 26] + 26 - o4) % 26;
        c = ukw[c];
        c = (r4.inv[(c + o4) % 26] + 26 - o4) % 26;
        c = (rl.inv[(c + ol) % 26] + 26 - ol) % 26;
        c = (rm.inv[(c + om) % 26] + 26 - om) % 26;
        c = (rr.inv[(c + orr) % 26] + 26 - orr) % 26;
        ct[i] = plug[c];
    }
}

static void run_enigma_g312(const Rotor& rl, const Rotor& rm, const Rotor& rr,
                            int pu, int pl, int pm, int pr, int gu, int gl, int gm, int gr,
                            const uint8_t* pt, uint8_t* ct, int n) {
    for (int i = 0; i < n; ++i) {
        bool sm = ((rr.notch_mask >> pr) & 1u) != 0;
        bool sl = sm && (((rm.notch_mask >> pm) & 1u) != 0);
        bool su = sl && (((rl.notch_mask >> pl) & 1u) != 0);
        pr = (pr + 1) % 26;
        if (sm) pm = (pm + 1) % 26;
        if (sl) pl = (pl + 1) % 26;
        if (su) pu = (pu + 1) % 26;
        int ou = (pu - gu + 26) % 26, ol = (pl - gl + 26) % 26, om = (pm - gm + 26) % 26, orr = (pr - gr + 26) % 26;
        uint8_t c = ETW_QWERTZ.inv[pt[i]]; // keyboard letter -> QWERTZ entry contact
        c = (rr.fwd[(c + orr) % 26] + 26 - orr) % 26;
        c = (rm.fwd[(c + om) % 26] + 26 - om) % 26;
        c = (rl.fwd[(c + ol) % 26] + 26 - ol) % 26;
        c = (UKW_G312[(c + ou) % 26] + 26 - ou) % 26;
        c = (rl.inv[(c + ol) % 26] + 26 - ol) % 26;
        c = (rm.inv[(c + om) % 26] + 26 - om) % 26;
        c = (rr.inv[(c + orr) % 26] + 26 - orr) % 26;
        ct[i] = ETW_QWERTZ.fwd[c]; // QWERTZ exit contact -> lamp letter
    }
}

static bool run_self_tests() {
    // 1) Enigma I Operation Barbarossa 1941 authentic test vector
    {
        uint8_t plug[26]; for (int i = 0; i < 26; ++i) plug[i] = uint8_t(i);
        const char* pairs = "AVBSCGDLFUHZINKMOWRX";
        for (int k = 0; k < 20; k += 2) {
            uint8_t a = pairs[k] - 'A', b = pairs[k+1] - 'A';
            plug[a] = b; plug[b] = a;
        }
        auto ct_in = str_to_u8("EDPUDNRGYSZRCXNUYTPOMRMBOFKTBZREZKMLXLVEFGUEYSIOZVEQMIKUBPMMYLKLTTDEISMDICAGYKUACTCDOMOHWXMUUIAUBSTSLRNBZSZWNRFXWFYSSXJZVIJHIDISHPRKLKAYUPADTXQSPINQMATLPIFSVKDASCTACDPBOPVHJK");
        std::string exp_pt = "AUFKLXABTEILUNGXVONXKURTINOWAXKURTINOWAXNORDWESTLXSEBEZXSEBEZXUAFFLIEGERSTRASZERIQTUNGXDUBROWKIXDUBROWKIXOPOTSCHKAXOPOTSCHKAXUMXEINSAQTDREINULLXUHRANGETRETENXANGRIFFXINFXRGTX";
        std::vector<uint8_t> out(ct_in.size());
        // Rotors II-IV-V, Ring 02-21-12 (1,20,11), Pos BLA (1,11,0)
        run_enigma_m3(R_II, R_IV, R_V, UKW_B, plug, 1, 11, 0, 1, 20, 11, ct_in.data(), out.data(), (int)ct_in.size());
        std::string got; for (uint8_t x : out) got.push_back(char('A' + x));
        if (got != exp_pt) { std::fprintf(stderr, "SELF-TEST FAIL: Enigma I Barbarossa mismatch!\n"); return false; }
    }
    // 2) Enigma M4 U-264 (1942) authentic test vector
    {
        uint8_t plug[26]; for (int i = 0; i < 26; ++i) plug[i] = uint8_t(i);
        const char* pairs = "ATBLDFGJHMNWOPQYRZVX";
        for (int k = 0; k < 20; k += 2) {
            uint8_t a = pairs[k] - 'A', b = pairs[k+1] - 'A';
            plug[a] = b; plug[b] = a;
        }
        auto ct_in = str_to_u8("NCZWVUSXPNYMINHZXMQXSFWXWLKJAHSHNMCOCCAKUQPMKCSMHKSEINJUSBLKIOSXCKUBHMLLXCSJUSRRDVKOHULXWCCBGVLIYXEOAHXRHKKFVDREWEZLXOBAFGYUJQUKGRTVUKAMEURBVEKSUHHVOYHABCJWMAKLFKLMYFVNRIZRVVRTKOFDANJMOLBGFFLEOPRGTFLVRHOWOPBEKVWMUQFMPWPARMFHAGKXIIBG");
        std::string exp_pt = "VONVONJLOOKSJHFFTTTEINSEINSDREIZWOYYQNNSNEUNINHALTXXBEIANGRIFFUNTERWASSERGEDRUECKTYWABOSXLETZTERGEGNERSTANDNULACHTDREINULUHRMARQUANTONJOTANEUNACHTSEYHSDREIYZWOZWONULGRADYACHTSMYSTOSSENACHXEKNSVIERMBFAELLTYNNNNNNOOOVIERYSICHTEINSNULL";
        std::vector<uint8_t> out(ct_in.size());
        // Beta-II-IV-I, UKW-B-Thin, Ring a-a-a-v (0,0,0,21), Pos V-J-N-A (21,9,13,0)
        run_enigma_m4(R_BETA, R_II, R_IV, R_I, UKW_B_THIN, plug, 21, 9, 13, 0, 0, 0, 0, 21, ct_in.data(), out.data(), (int)ct_in.size());
        std::string got; for (uint8_t x : out) got.push_back(char('A' + x));
        if (got != exp_pt) { std::fprintf(stderr, "SELF-TEST FAIL: Enigma M4 U-264 mismatch!\n"); return false; }
    }
    // 3) Enigma G-312 involution, zero-fixed-point, and exact reciprocity check with QWERTZ ETW
    {
        for (int i = 0; i < 26; ++i) {
            if (UKW_G312[i] == i || UKW_G312[UKW_G312[i]] != i) {
                std::fprintf(stderr, "SELF-TEST FAIL: UKW_G312 invalid involution!\n"); return false;
            }
        }
        auto pt = str_to_u8("ABWEHRENIGMAGDREIHUNDERTZWOELFTESTVEKTORMITQWERTZETW");
        std::vector<uint8_t> ct(pt.size()), rt(pt.size());
        run_enigma_g312(RG_I, RG_II, RG_III, 5, 11, 2, 19, 0, 3, 7, 14, pt.data(), ct.data(), (int)pt.size());
        for (size_t i = 0; i < pt.size(); ++i) {
            if (ct[i] == pt[i]) { std::fprintf(stderr, "SELF-TEST FAIL: G-312 fixed point!\n"); return false; }
        }
        run_enigma_g312(RG_I, RG_II, RG_III, 5, 11, 2, 19, 0, 3, 7, 14, ct.data(), rt.data(), (int)ct.size());
        if (rt != pt) { std::fprintf(stderr, "SELF-TEST FAIL: G-312 reciprocity failed!\n"); return false; }
    }
    return true;
}

static void encrypt_enigma(MachineModel model, std::mt19937_64& rng, const uint8_t* pt, uint8_t* ct, int n) {
    uint8_t plug[26];
    for (int i = 0; i < 26; ++i) plug[i] = uint8_t(i);
    if (model != MODEL_ENIGMA_G312) {
        uint8_t sh[26];
        for (int i = 0; i < 26; ++i) sh[i] = uint8_t(i);
        for (int i = 25; i > 0; --i) std::swap(sh[i], sh[rng() % (i + 1)]);
        for (int k = 0; k < 20; k += 2) {
            plug[sh[k]] = sh[k + 1];
            plug[sh[k + 1]] = sh[k];
        }
    }
    if (model == MODEL_ENIGMA_I || model == MODEL_M3) {
        int nrot = (model == MODEL_ENIGMA_I) ? 5 : 8;
        int idx[8] = {0,1,2,3,4,5,6,7};
        for (int i = nrot - 1; i > 0; --i) std::swap(idx[i], idx[rng() % (i + 1)]);
        const auto& ukw = (rng() & 1) ? UKW_B : UKW_C;
        run_enigma_m3(M3_ROTORS[idx[0]], M3_ROTORS[idx[1]], M3_ROTORS[idx[2]], ukw, plug,
                      int(rng()%26), int(rng()%26), int(rng()%26),
                      int(rng()%26), int(rng()%26), int(rng()%26), pt, ct, n);
    } else if (model == MODEL_M4) {
        int idx[8] = {0,1,2,3,4,5,6,7};
        for (int i = 7; i > 0; --i) std::swap(idx[i], idx[rng() % (i + 1)]);
        const auto& ukw = (rng() & 1) ? UKW_B_THIN : UKW_C_THIN;
        run_enigma_m4(M4_FOURTH[rng() & 1], M3_ROTORS[idx[0]], M3_ROTORS[idx[1]], M3_ROTORS[idx[2]], ukw, plug,
                      int(rng()%26), int(rng()%26), int(rng()%26), int(rng()%26),
                      int(rng()%26), int(rng()%26), int(rng()%26), int(rng()%26), pt, ct, n);
    } else {
        int idx[3] = {0,1,2};
        for (int i = 2; i > 0; --i) std::swap(idx[i], idx[rng() % (i + 1)]);
        run_enigma_g312(G_ROTORS[idx[0]], G_ROTORS[idx[1]], G_ROTORS[idx[2]],
                        int(rng()%26), int(rng()%26), int(rng()%26), int(rng()%26),
                        int(rng()%26), int(rng()%26), int(rng()%26), int(rng()%26), pt, ct, n);
    }
}

static double binom_tail_ge(int k, int n, double p) {
    double sum = 0.0;
    double lgamma_n1 = std::lgamma(n + 1.0);
    double lp = std::log(p), lq = std::log(1.0 - p);
    for (int i = k; i <= n; ++i) {
        double log_pmf = lgamma_n1 - std::lgamma(i + 1.0) - std::lgamma(n - i + 1.0) + i * lp + (n - i) * lq;
        sum += std::exp(log_pmf);
    }
    return sum;
}

static double binom_tail_le(int k, int n, double p) {
    double sum = 0.0;
    double lgamma_n1 = std::lgamma(n + 1.0);
    double lp = std::log(p), lq = std::log(1.0 - p);
    for (int i = 0; i <= k; ++i) {
        double log_pmf = lgamma_n1 - std::lgamma(i + 1.0) - std::lgamma(n - i + 1.0) + i * lp + (n - i) * lq;
        sum += std::exp(log_pmf);
    }
    return sum;
}

// Exact distribution convolution for independent 5-letter (and 4-letter) blocks under uniform 26-letter alphabet
static double exact_block_conv_le(int k_max, int n_five_blocks, int n_four_blocks) {
    double N5 = std::pow(26.0, 5.0);
    std::map<int, double> p5 = {
        {0, 26.0*25*24*23*22 / N5},
        {1, 10.0*26*25*24*23 / N5},
        {2, 15.0*26*25*24 / N5},
        {3, 10.0*26*25*24 / N5},
        {4, 10.0*26*25 / N5},
        {6,  5.0*26*25 / N5},
        {10, 26.0 / N5}
    };
    double N4 = std::pow(26.0, 4.0);
    std::map<int, double> p4 = {
        {0, 26.0*25*24*23 / N4},
        {1,  6.0*26*25*24 / N4},
        {2,  3.0*26*25 / N4},
        {3,  4.0*26*25 / N4},
        {6, 26.0 / N4}
    };
    auto conv = [](const std::map<int, double>& a, const std::map<int, double>& b) {
        std::map<int, double> out;
        for (const auto& x : a) for (const auto& y : b) out[x.first + y.first] += x.second * y.second;
        return out;
    };
    std::map<int, double> d = {{0, 1.0}};
    for (int i = 0; i < n_four_blocks; ++i) d = conv(d, p4);
    for (int i = 0; i < n_five_blocks; ++i) d = conv(d, p5);
    double s = 0.0;
    for (const auto& x : d) if (x.first <= k_max) s += x.second;
    return s;
}

struct HimmlerVariant {
    std::string name;
    std::string desc;
    std::string grundstellung; // 3 unenciphered chars (NEVER pooled into Enigma ciphertext null!)
    std::string enc_ind;       // 3 enciphered message-key chars (RST or RSG)
    std::string kenngruppe;    // 5 unenciphered Kenngruppe chars (NEVER pooled into Enigma ciphertext null!)
    std::string body;          // 92 enciphered ciphertext body chars (PRIMARY test target)
};

int main(int argc, char** argv) {
    int n_trials = 100000;
    int n_threads = 6;
    std::string out_json = "mc_100k_results.json";
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--trials") == 0 && i + 1 < argc) n_trials = std::atoi(argv[++i]);
        else if (std::strcmp(argv[i], "--threads") == 0 && i + 1 < argc) n_threads = std::atoi(argv[++i]);
        else if (std::strcmp(argv[i], "--out") == 0 && i + 1 < argc) out_json = argv[++i];
    }

    if (!run_self_tests()) return 2;
    std::printf("SELF_TEST_PASS: Enigma I (Barbarossa 1941), Enigma M4 (U-264 1942), Abwehr Enigma G-312 (QWERTZ ETW)\n");

    // 1. ALL disputed Himmler #6206 reading variants
    //    NOTE: grundstellung (HIQ) & kenngruppe (HITLU) are unenciphered Wehrmacht operator fields and are NEVER
    //    pooled into the primary ciphertext body_92 test or secondary strictly-within-field enc_95 (enc_ind | body_92) test.
    std::vector<HimmlerVariant> h_vars = {
        {
            "canonical_scan",
            "Primary Feldafing scan (Enigma-Himmler.jpg): MUWLQ, HSWYE, OWUPQ, RTUVS",
            "HIQ", "RST", "HITLU",
            "TSUNQRTLIABFTQRMUWLQVNITRSETNQIPKLMAHEEFDCABCUWORUHSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPQRTUVSWM"
        },
        {
            "variant_2019_schmeh_blog",
            "2019 Cipherbrain / Schmeh forum reading (BSWYE, MUWLI, RFTQR, OWUPG)",
            "HIQ", "RST", "HITLU",
            "TSUNQRTLIARFTQRMUWLIVNITRSETNQIPKLMAHEEFDCABCUWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPGRTUVSWM"
        },
        {
            "variant_2023_thesis_alt",
            "Thesis alt reading (MUWLG, UWORU->NWORU, BSWYE, EZGFR)",
            "HIQ", "RST", "HITLU",
            "TSUNQRTLIABFTQRMUWLGVNITRSETNQIPKLMAHEEFDCABCNWORUBSWYEBGZFDTXCBXDVDUCEZGFRKYILXOWUPQRTUVSWM"
        },
        {
            "variant_hiqrst_g_and_hitln",
            "Disputed header/kenngruppe (HIQRSG / HITLN / MUWLG / BSWYE / OWUPG)",
            "HIQ", "RSG", "HITLN",
            "TSUNQRTLIABFTQRMUWLGVNITRSETNQIPKLMAHEEFDCABCUWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPGRTUVSWM"
        },
        {
            "variant_adversarial_antigap",
            "Adversarial lower-bound override (l->i in LI/KL, e->c in EF, q->g in NQ/PQ, u->n in OWUPQ->OWNPG & UV, plus MUWLG/BSWYE/NWORU; zero invented transitions)",
            "HIQ", "RSG", "HITLN",
            "TSUNQRTIIABFTQRMUWLGVNITRSETNGIPKIMAHECFDCABCNWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWNPGRTNVSWM"
        },
        {
            "variant_with_hypothetical_J",
            "Adversarial J-injection check: replaces ambiguous I in IPKLM with J to test sensitivity without J==0",
            "HIQ", "RST", "HITLU",
            "TSUNQRTLIABFTQRMUWLQVNITRSETNQJPKLMAHEEFDCABCUWORUHSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPQRTUVSWM"
        }
    };

    // 2. Sept 29-30, 1941 Ultimate Enigma Challenge (headers & 5-letter Kenngruppen stripped on all 4!)
    const std::string s_byqmz_raw = "NYZKYDOEMGPSDUHMLHJATWMYCHIF-YMAESTAVLCGCNLGMZIQUSQNRAIKYJDETUEXOJQPGXQSCEXENOSFASJVTGBHXTVGQTWKEWPPRIVYJEHEWNGPFUEAZTUWZUQBLNBYETZVSUAJSEASZXYFTUMOSHURQESSTQMPAOPBFTY";
    const std::string s_byqmz = "NYZKYDOEMGPSDUHMLHJATWMYCHIFYMAESTAVLCGCNLGMZIQUSQNRAIKYJDETUEXOJQPGXQSCEXENOSFASJVTGBHXTVGQTWKEWPPRIVYJEHEWNGPFUEAZTUWZUQBLNBYETZVSUAJSEASZXYFTUMOSHURQESSTQMPAOPBFTY";
    const std::string s_fkqlz = "DNXLIAGVIQBUWMHYCAMDFBAEQVGXMRCEPGARIHRKRTDLNYVCSWUFHIXLXPUCESNOLNAHZDKPNVBFSOKBPCTGDKOFMTWGSYOUTQRMPWWZORK";
    const std::string s_xfedt = "ZYOQHTSAFRLQCHZURCWOILRXGMCBFZKAPYDUMHVCATDPSEAKYSZEGFKGINXWRNQVOIDFANGLRXNUHGTVFCNEXBPWYMZFBXOAU";
    const std::string s_qtxma = "JIMOYEZAYMRVLEBSOGXYKATSXJBGLAEJKYTYXJOEMYBLOEMZOKSRMTAVLBEXJAMOESRXYTVAOEYARYXKCJIEMEISHTKAYVXXAJWCZQCYPXMEHABLKYJYASOEIJYXOGXZTLBASZEESTAGXJVNWCBJZBYQYTM";

    auto compute_group_within5 = [](const std::string& raw) -> std::pair<int,int> {
        int rep = 0, pairs = 0;
        int n = (int)raw.size();
        for (int b = 0; b + 5 <= n; b += 5) {
            for (int i = 0; i < 5; ++i) {
                char a = raw[b + i]; if (a < 'A' || a > 'Z') continue;
                for (int j = i + 1; j < 5; ++j) {
                    char c = raw[b + j]; if (c < 'A' || c > 'Z') continue;
                    pairs++; if (a == c) rep++;
                }
            }
        }
        return {rep, pairs};
    };

    auto w5_byqmz = compute_group_within5(s_byqmz_raw);
    auto w5_fkqlz = compute_group_within5(s_fkqlz);
    auto w5_xfedt = compute_group_within5(s_xfedt);
    auto w5_qtxma = compute_group_within5(s_qtxma);
    int trio_w5_rep = w5_byqmz.first + w5_fkqlz.first + w5_xfedt.first;
    int trio_w5_pairs = w5_byqmz.second + w5_fkqlz.second + w5_xfedt.second;
    int quad_w5_rep = trio_w5_rep + w5_qtxma.first;
    int quad_w5_pairs = trio_w5_pairs + w5_qtxma.second;

    auto phase_within5 = [](const std::vector<std::string>& raws, int off) -> std::pair<int,int> {
        int rep = 0, pairs = 0;
        for (const auto& s : raws) {
            for (int b = off; b + 5 <= (int)s.size(); b += 5) {
                for (int i = 0; i < 5; ++i) {
                    char a = s[b+i]; if (a < 'A' || a > 'Z') continue;
                    for (int j = i + 1; j < 5; ++j) {
                        char c = s[b+j]; if (c < 'A' || c > 'Z') continue;
                        pairs++; if (a == c) rep++;
                    }
                }
            }
        }
        return {rep, pairs};
    };

    // Pure lag 1..4 split into same-5-group vs cross-5-group pairs across the Quad!
    int same_grp_rep = 0, same_grp_pairs = 0, cross_grp_rep = 0, cross_grp_pairs = 0;
    std::vector<std::string> quad_raws = {s_byqmz_raw, s_fkqlz, s_xfedt, s_qtxma};
    for (const auto& s : quad_raws) {
        int n = (int)s.size();
        for (int i = 0; i < n; ++i) {
            if (s[i] < 'A' || s[i] > 'Z') continue;
            for (int lag = 1; lag <= 4 && i + lag < n; ++lag) {
                int j = i + lag;
                if (s[j] < 'A' || s[j] > 'Z') continue;
                bool same = (i / 5) == (j / 5);
                if (same) { same_grp_pairs++; if (s[i] == s[j]) same_grp_rep++; }
                else { cross_grp_pairs++; if (s[i] == s[j]) cross_grp_rep++; }
            }
        }
    }

    // 3. Batch C *3 (7 messages, N=577 letters, preserving the 2 blank grid boxes on 29091941-004 BCSSF -> 568 contiguous transitions)
    const std::vector<std::pair<std::string, std::string>> star3_msgs = {
        {"2909_001_CSBTR", "CSBTRYZUZACBDXYEIKFGSRQPOATBSNVRDPMHIXLNVXVQPOUVABUDCEFGHLMCBTMOMAYAZYDHWXEBCDHIKSLPIQVERUFVGEFGKLMNAUVAXDRSTOP"},
        {"2909_002_FTBCO", "FTBCOLMNNOBATMSPMDFHCAQZHHILAKVCUXENORSHQMEBCEFGYZBADFHNQEULFGADHFHICGEDCBZOGDILOLTUNVCHHMPMPYOQUNTVOSNAU"},
        {"2909_003_SSRAC", "SSRACZWEOGNUDLOBOHTAVGXWPBXYPFREMZKZAI"},
        {"2909_004_BCSSF", "BCSSFOPQRNLHMTMPEWCCRADUTEDIKKWNVSOUHNLFOL-EDIPG-ZMGGNBELADYNFUIMKCQLHHSXQRTAWSXYYGRHDBVUHASS"},
        {"2909_005_AOKAX", "AOKAXCYNXGENSMVEBFGHQRMTEONMZYSEOXYTWCZXBSLZCPEXYTZBSALDEFYTGHIZLAEMQSOTLKXMLFLZBRSQEVALTMIESHQXTKAQTH"},
        {"3009_014_YDFZS", "YDFZSWENOKIVAWYUTKWOXMPKEABHENGCBVXLNEBFQLGYOUVUISAGOQKEUFXOZFQMDTXDLZCDLSTMXIBPE"},
        {"3009_014a_SDPLM","SDPLMQTGSAPXANDLOVDTXYDNARTQPVLMGADCYFINRTYDVLANT"}
    };
    int star3_N = 0, star3_pairs = 0, star3_J = 0, star3_adj1 = 0, star3_adj1_25 = 0, star3_p1 = 0;
    for (const auto& kv : star3_msgs) {
        auto m = compute_raw_adj_metrics(kv.second);
        star3_N += m.letters;
        star3_pairs += m.pairs;
        star3_J += m.j_count;
        star3_adj1 += m.adj1;
        star3_adj1_25 += m.adj1_25;
        star3_p1 += m.diff_p1;
    }

    // Precompute strictly within-field observed metrics for every Himmler variant
    struct ObsH {
        Metrics body;       // 92 enciphered body chars, 91 transitions (PRIMARY)
        int enc95_p1 = 0;   // enc_ind(3, 2 steps) + body(92, 91 steps) = 93 strictly within-field steps (NO cross-field step!)
        int enc95_adj1 = 0;
        int enc95_j0 = 0;
        int cilly_p1 = 0;   // qualitative unenciphered HIQ (2 steps) + HITLU (4 steps)
    };
    std::vector<ObsH> obs_h(h_vars.size());
    for (size_t i = 0; i < h_vars.size(); ++i) {
        auto vb = str_to_u8(h_vars[i].body);
        auto vi = str_to_u8(h_vars[i].enc_ind);
        auto vg = str_to_u8(h_vars[i].grundstellung);
        auto vk = str_to_u8(h_vars[i].kenngruppe);
        obs_h[i].body = compute_metrics(vb.data(), (int)vb.size());
        Metrics mi = compute_metrics(vi.data(), (int)vi.size());
        Metrics mg = compute_metrics(vg.data(), (int)vg.size());
        Metrics mk = compute_metrics(vk.data(), (int)vk.size());
        obs_h[i].enc95_p1 = mi.diff_p1 + obs_h[i].body.diff_p1;
        obs_h[i].enc95_adj1 = mi.adj1 + obs_h[i].body.adj1;
        obs_h[i].enc95_j0 = (mi.j_zero && obs_h[i].body.j_zero) ? 1 : 0;
        obs_h[i].cilly_p1 = mg.diff_p1 + mk.diff_p1;
    }

    auto m_xfedt = compute_metrics(str_to_u8(s_xfedt).data(), (int)s_xfedt.size());
    auto m_byqmz = compute_metrics(str_to_u8(s_byqmz).data(), (int)s_byqmz.size());
    // Compute BYQMZ lag 1..4 strictly on dash-preserved raw grid so per-message pairs sum to same+cross = 2,056
    {
        int r_rep = 0, r_pairs = 0, n = (int)s_byqmz_raw.size();
        for (int i = 0; i < n; ++i) {
            if (s_byqmz_raw[i] < 'A' || s_byqmz_raw[i] > 'Z') continue;
            for (int lag = 1; lag <= 4 && i + lag < n; ++lag) {
                char b = s_byqmz_raw[i + lag];
                if (b < 'A' || b > 'Z') continue;
                r_pairs++; if (s_byqmz_raw[i] == b) r_rep++;
            }
        }
        m_byqmz.lag14_rep = r_rep;
        m_byqmz.lag14_pairs = r_pairs;
    }
    auto m_fkqlz = compute_metrics(str_to_u8(s_fkqlz).data(), (int)s_fkqlz.size());
    auto m_qtxma = compute_metrics(str_to_u8(s_qtxma).data(), (int)s_qtxma.size());

    double exact_trio_p = exact_block_conv_le(trio_w5_rep, 72, 1);
    double exact_quad_p = exact_block_conv_le(quad_w5_rep, 103, 1);

    std::printf("=== WAVE-7 LOOP 2 (v2) EXACT OBSERVED STATS ===\n");
    for (size_t i = 0; i < h_vars.size(); ++i) {
        const auto& o = obs_h[i];
        std::printf("[Himmler %-28s] body(92,91st): +1=%2d adj1=%2d J0=%d | enc95(93st,no-bridge): +1=%2d adj1=%2d J0=%d | unenc_cilly_p1=%d\n",
            h_vars[i].name.c_str(), o.body.diff_p1, o.body.adj1, o.body.j_zero,
            o.enc95_p1, o.enc95_adj1, o.enc95_j0, o.cilly_p1);
    }
    std::printf("[Sept30 Trio] within5=%d/%d (binom=%.3e, exact_conv=%.3e) | [Quad+QTXMA] within5=%d/%d (binom=%.3e, exact_conv=%.3e)\n",
        trio_w5_rep, trio_w5_pairs, binom_tail_le(trio_w5_rep, trio_w5_pairs, 1.0/26.0), exact_trio_p,
        quad_w5_rep, quad_w5_pairs, binom_tail_le(quad_w5_rep, quad_w5_pairs, 1.0/26.0), exact_quad_p);
    std::printf("[Sept30 Lag1..4 Split] same_5group=%d/%d (%.3f%%) vs cross_5group=%d/%d (%.3f%%)\n",
        same_grp_rep, same_grp_pairs, 100.0*same_grp_rep/same_grp_pairs,
        cross_grp_rep, cross_grp_pairs, 100.0*cross_grp_rep/cross_grp_pairs);
    std::printf("[Batch C *3] 7 msgs N=%d pairs=%d J=%d (p=%.3e) adj1=%d/%d (p=%.3e) adj1_25=%d diff+1=%d\n",
        star3_N, star3_pairs, star3_J, std::pow(25.0/26.0, star3_N),
        star3_adj1, star3_pairs, binom_tail_ge(star3_adj1, star3_pairs, 50.0/676.0), star3_adj1_25, star3_p1);

    auto pt_pool = str_to_u8(GERMAN_PT_POOL);
    int pool_len = (int)pt_pool.size();

    struct ModelCounts {
        std::vector<uint64_t> h_body_p1, h_body_a1, h_body_p1_j0;
        std::vector<uint64_t> h_enc95_p1, h_enc95_a1, h_enc95_p1_j0;
        uint64_t trio_w5_le = 0;
        uint64_t quad_w5_le = 0;
        uint64_t xfedt_w5_le = 0;
        uint64_t xfedt_lag14_le = 0;
        uint64_t star3_j0 = 0;
        uint64_t star3_adj1_ge = 0;
        uint64_t star3_both = 0;
        double sum_h92_p1 = 0, sum_h92_p1_sq = 0;
        double sum_h95_p1 = 0, sum_h95_p1_sq = 0;
        double sum_quad_w5 = 0, sum_quad_w5_sq = 0;
        double sum_star3_adj1 = 0, sum_star3_adj1_sq = 0;
        int max_h92_p1 = 0, max_h95_p1 = 0, min_quad_w5 = 999999, max_star3_adj1 = 0;
        std::array<uint64_t, 40> hist_h92_p1{};
        std::array<uint64_t, 40> hist_h95_p1{};
        std::array<uint64_t, 120> hist_quad_w5{};
        std::array<uint64_t, 140> hist_star3_adj1{};

        void init(size_t nv) {
            h_body_p1.assign(nv, 0); h_body_a1.assign(nv, 0); h_body_p1_j0.assign(nv, 0);
            h_enc95_p1.assign(nv, 0); h_enc95_a1.assign(nv, 0); h_enc95_p1_j0.assign(nv, 0);
        }
    };

    std::vector<ModelCounts> results(4);
    for (int m = 0; m < 4; ++m) results[m].init(h_vars.size());

    // Exact Batch C *3 segment lengths (BCSSF split by its 2 blank boxes into 42 + 5 + 44 = 91 letters, 88 contiguous pairs; total 568 pairs)
    // Wait: simulating BCSSF as one 93-slot Enigma stream and skipping blank slots 42 and 48 matches the exact wartime intercept!
    const int s3_lens[7] = {111, 105, 38, 93, 102, 81, 49};

    for (int m = 0; m < 4; ++m) {
        std::vector<ModelCounts> t_res(n_threads);
        for (int t = 0; t < n_threads; ++t) t_res[t].init(h_vars.size());
        std::vector<std::thread> ths;
        for (int t = 0; t < n_threads; ++t) {
            int start = (n_trials * t) / n_threads;
            int end   = (n_trials * (t + 1)) / n_threads;
            ths.emplace_back([&, m, t, start, end]() {
                std::mt19937_64 rng(0x5741564537ULL ^ (uint64_t(m) << 32) ^ (uint64_t(t) * 0x9E3779B97F4A7C15ULL));
                auto& mc = t_res[t];
                uint8_t buf[200], indbuf[4];
                for (int tr = start; tr < end; ++tr) {
                    // A) Himmler: 92-char ciphertext body + independent 3-char enciphered message key (zero cross-field step!)
                    int off = int(rng() % (pool_len - 92));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, 92);
                    Metrics mb = compute_metrics(buf, 92);
                    int off_i = int(rng() % (pool_len - 3));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off_i, indbuf, 3);
                    Metrics mi = compute_metrics(indbuf, 3);
                    int e95_p1 = mb.diff_p1 + mi.diff_p1;
                    int e95_a1 = mb.adj1 + mi.adj1;
                    int e95_j0 = (mb.j_zero && mi.j_zero) ? 1 : 0;

                    mc.sum_h92_p1 += mb.diff_p1;
                    mc.sum_h92_p1_sq += double(mb.diff_p1) * mb.diff_p1;
                    if (mb.diff_p1 > mc.max_h92_p1) mc.max_h92_p1 = mb.diff_p1;
                    if (mb.diff_p1 < 40) mc.hist_h92_p1[mb.diff_p1]++;

                    mc.sum_h95_p1 += e95_p1;
                    mc.sum_h95_p1_sq += double(e95_p1) * e95_p1;
                    if (e95_p1 > mc.max_h95_p1) mc.max_h95_p1 = e95_p1;
                    if (e95_p1 < 40) mc.hist_h95_p1[e95_p1]++;

                    for (size_t vi = 0; vi < h_vars.size(); ++vi) {
                        if (mb.diff_p1 >= obs_h[vi].body.diff_p1) mc.h_body_p1[vi]++;
                        if (mb.adj1    >= obs_h[vi].body.adj1)    mc.h_body_a1[vi]++;
                        if (mb.diff_p1 >= obs_h[vi].body.diff_p1 && (!obs_h[vi].body.j_zero || mb.j_zero)) mc.h_body_p1_j0[vi]++;
                        if (e95_p1 >= obs_h[vi].enc95_p1) mc.h_enc95_p1[vi]++;
                        if (e95_a1 >= obs_h[vi].enc95_adj1) mc.h_enc95_a1[vi]++;
                        if (e95_p1 >= obs_h[vi].enc95_p1 && (!obs_h[vi].enc95_j0 || e95_j0)) mc.h_enc95_p1_j0[vi]++;
                    }

                    // B) Sept 29-30 (4 independent authentic Enigma encryptions of exact lengths)
                    int tw5 = 0;
                    off = int(rng() % (pool_len - 167));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, 167);
                    for (int b = 0; b + 5 <= 167; b += 5) {
                        for (int i = 0; i < 5; ++i) {
                            if (b + i == 28) continue;
                            for (int j = i + 1; j < 5; ++j) {
                                if (b + j == 28) continue;
                                if (buf[b+i] == buf[b+j]) tw5++;
                            }
                        }
                    }
                    off = int(rng() % (pool_len - 107));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, 107);
                    tw5 += compute_metrics(buf, 107).within5_rep;
                    off = int(rng() % (pool_len - 97));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, 97);
                    Metrics mx = compute_metrics(buf, 97);
                    tw5 += mx.within5_rep;
                    if (mx.within5_rep <= w5_xfedt.first) mc.xfedt_w5_le++;
                    if (mx.lag14_rep <= m_xfedt.lag14_rep) mc.xfedt_lag14_le++;
                    if (tw5 <= trio_w5_rep) mc.trio_w5_le++;
                    off = int(rng() % (pool_len - 155));
                    encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, 155);
                    int qw5 = tw5 + compute_metrics(buf, 155).within5_rep;
                    if (qw5 <= quad_w5_rep) mc.quad_w5_le++;
                    mc.sum_quad_w5 += qw5;
                    mc.sum_quad_w5_sq += double(qw5) * qw5;
                    if (qw5 < mc.min_quad_w5) mc.min_quad_w5 = qw5;
                    if (qw5 < 120) mc.hist_quad_w5[qw5]++;

                    // C) Batch C *3 (7 independent Enigma encryptions; msg 3 skips blank grid slots 42 & 48 -> 577 letters, 568 contiguous pairs)
                    int s3j = 0, s3a = 0;
                    for (int k = 0; k < 7; ++k) {
                        int L = s3_lens[k];
                        off = int(rng() % (pool_len - L));
                        encrypt_enigma((MachineModel)m, rng, pt_pool.data() + off, buf, L);
                        if (k == 3) {
                            int prev = -1;
                            for (int i = 0; i < L; ++i) {
                                if (i == 42 || i == 48) { prev = -1; continue; }
                                if (buf[i] == 9) s3j++;
                                if (prev >= 0 && std::abs(int(buf[i]) - prev) == 1) s3a++;
                                prev = int(buf[i]);
                            }
                        } else {
                            Metrics mk = compute_metrics(buf, L);
                            if (!mk.j_zero) s3j++;
                            s3a += mk.adj1;
                        }
                    }
                    if (s3j == 0) mc.star3_j0++;
                    if (s3a >= star3_adj1) mc.star3_adj1_ge++;
                    if (s3j == 0 && s3a >= star3_adj1) mc.star3_both++;
                    mc.sum_star3_adj1 += s3a;
                    mc.sum_star3_adj1_sq += double(s3a) * s3a;
                    if (s3a > mc.max_star3_adj1) mc.max_star3_adj1 = s3a;
                    if (s3a < 140) mc.hist_star3_adj1[s3a]++;
                }
            });
        }
        for (auto& th : ths) th.join();
        auto& dst = results[m];
        for (int t = 0; t < n_threads; ++t) {
            const auto& s = t_res[t];
            for (size_t vi = 0; vi < h_vars.size(); ++vi) {
                dst.h_body_p1[vi] += s.h_body_p1[vi];
                dst.h_body_a1[vi] += s.h_body_a1[vi];
                dst.h_body_p1_j0[vi] += s.h_body_p1_j0[vi];
                dst.h_enc95_p1[vi] += s.h_enc95_p1[vi];
                dst.h_enc95_a1[vi] += s.h_enc95_a1[vi];
                dst.h_enc95_p1_j0[vi] += s.h_enc95_p1_j0[vi];
            }
            dst.trio_w5_le += s.trio_w5_le;
            dst.quad_w5_le += s.quad_w5_le;
            dst.xfedt_w5_le += s.xfedt_w5_le;
            dst.xfedt_lag14_le += s.xfedt_lag14_le;
            dst.star3_j0 += s.star3_j0;
            dst.star3_adj1_ge += s.star3_adj1_ge;
            dst.star3_both += s.star3_both;
            dst.sum_h92_p1 += s.sum_h92_p1;
            dst.sum_h92_p1_sq += s.sum_h92_p1_sq;
            dst.sum_h95_p1 += s.sum_h95_p1;
            dst.sum_h95_p1_sq += s.sum_h95_p1_sq;
            dst.sum_quad_w5 += s.sum_quad_w5;
            dst.sum_quad_w5_sq += s.sum_quad_w5_sq;
            dst.sum_star3_adj1 += s.sum_star3_adj1;
            dst.sum_star3_adj1_sq += s.sum_star3_adj1_sq;
            if (s.max_h92_p1 > dst.max_h92_p1) dst.max_h92_p1 = s.max_h92_p1;
            if (s.max_h95_p1 > dst.max_h95_p1) dst.max_h95_p1 = s.max_h95_p1;
            if (s.min_quad_w5 < dst.min_quad_w5) dst.min_quad_w5 = s.min_quad_w5;
            if (s.max_star3_adj1 > dst.max_star3_adj1) dst.max_star3_adj1 = s.max_star3_adj1;
            for (int k = 0; k < 40; ++k) { dst.hist_h92_p1[k] += s.hist_h92_p1[k]; dst.hist_h95_p1[k] += s.hist_h95_p1[k]; }
            for (int k = 0; k < 120; ++k) dst.hist_quad_w5[k] += s.hist_quad_w5[k];
            for (int k = 0; k < 140; ++k) dst.hist_star3_adj1[k] += s.hist_star3_adj1[k];
        }
        std::printf("[%s | %d] body92>=%d: %llu (w/J0: %llu, max=%d) | enc95>=%d: %llu (w/J0: %llu, max=%d) | Quad w5<=%d: %llu (min=%d) | Star3 J0:%llu adj1>=%d:%llu both:%llu (max=%d)\n",
            MODEL_NAMES[m], n_trials,
            obs_h[0].body.diff_p1, (unsigned long long)dst.h_body_p1[0], (unsigned long long)dst.h_body_p1_j0[0], dst.max_h92_p1,
            obs_h[0].enc95_p1, (unsigned long long)dst.h_enc95_p1[0], (unsigned long long)dst.h_enc95_p1_j0[0], dst.max_h95_p1,
            quad_w5_rep, (unsigned long long)dst.quad_w5_le, dst.min_quad_w5,
            (unsigned long long)dst.star3_j0, star3_adj1, (unsigned long long)dst.star3_adj1_ge, (unsigned long long)dst.star3_both, dst.max_star3_adj1);
    }

    std::ofstream jf(out_json);
    if (!jf) {
        std::fprintf(stderr, "ERROR: Failed to open output JSON path: %s\n", out_json.c_str());
        return 1;
    }
    jf << std::setprecision(10);
    jf << "{\n";
    jf << "  \"schema_version\": \"wave7_loop2_v2_gate5_remediated\",\n";
    jf << "  \"self_tests_passed\": true,\n";
    jf << "  \"trials_per_model\": " << n_trials << ",\n";
    jf << "  \"total_enigma_trials\": " << (n_trials * 4) << ",\n";
    jf << "  \"models\": [\"Enigma_I\", \"Enigma_M3\", \"Enigma_M4\", \"Enigma_G312\"],\n";

    // Himmler section
    jf << "  \"himmler_6206\": {\n";
    jf << "    \"model_null_summaries\": {\n";
    for (int m = 0; m < 4; ++m) {
        double mu92 = results[m].sum_h92_p1 / n_trials;
        double sd92 = std::sqrt(std::max(0.0, results[m].sum_h92_p1_sq / n_trials - mu92 * mu92));
        double mu95 = results[m].sum_h95_p1 / n_trials;
        double sd95 = std::sqrt(std::max(0.0, results[m].sum_h95_p1_sq / n_trials - mu95 * mu95));
        jf << "      \"" << MODEL_NAMES[m] << "\": {"
           << "\"body92_diff_p1_mean\": " << mu92 << ", \"body92_diff_p1_sd\": " << sd92 << ", \"body92_diff_p1_max_sim\": " << results[m].max_h92_p1
           << ", \"enc95_diff_p1_mean\": " << mu95 << ", \"enc95_diff_p1_sd\": " << sd95 << ", \"enc95_diff_p1_max_sim\": " << results[m].max_h95_p1
           << "}" << (m < 3 ? "," : "") << "\n";
    }
    jf << "    },\n";
    jf << "    \"variants\": [\n";
    for (size_t vi = 0; vi < h_vars.size(); ++vi) {
        const auto& o = obs_h[vi];
        double p_b_p1 = binom_tail_ge(o.body.diff_p1, 91, 25.0/676.0);
        double p_b_a1 = binom_tail_ge(o.body.adj1,    91, 50.0/676.0);
        double p_b_j0 = o.body.j_zero ? std::pow(25.0/26.0, 92) : 1.0;
        double p_b_cond = o.body.j_zero ? binom_tail_ge(o.body.diff_p1, 91, 23.0/625.0) * p_b_j0 : p_b_p1;
        double p_e_p1 = binom_tail_ge(o.enc95_p1,     93, 25.0/676.0);
        double p_e_j0 = o.enc95_j0 ? std::pow(25.0/26.0, 95) : 1.0;
        double p_e_cond = o.enc95_j0 ? binom_tail_ge(o.enc95_p1, 93, 23.0/625.0) * p_e_j0 : p_e_p1;
        jf << "      {\n";
        jf << "        \"name\": \"" << h_vars[vi].name << "\",\n";
        jf << "        \"desc\": \"" << h_vars[vi].desc << "\",\n";
        jf << "        \"grundstellung_unenc\": \"" << h_vars[vi].grundstellung << "\",\n";
        jf << "        \"enc_indicator\": \"" << h_vars[vi].enc_ind << "\",\n";
        jf << "        \"kenngruppe_unenc\": \"" << h_vars[vi].kenngruppe << "\",\n";
        jf << "        \"body\": \"" << h_vars[vi].body << "\",\n";
        jf << "        \"qualitative_unenc_cilly_diff_p1\": " << o.cilly_p1 << ",\n";
        jf << "        \"obs_body_92\": {\"n_letters\": 92, \"n_steps\": 91, \"diff_p1\": " << o.body.diff_p1
           << ", \"adj1\": " << o.body.adj1 << ", \"max_run\": " << o.body.max_run
           << ", \"j_zero\": " << o.body.j_zero
           << ", \"binom_p_diff_p1\": " << p_b_p1
           << ", \"binom_p_adj1\": " << p_b_a1
           << ", \"p_j0\": " << p_b_j0
           << ", \"combined_p_diff_p1_and_j0\": " << (p_b_p1 * p_b_j0)
           << ", \"exact_cond_p_diff_p1_and_j0\": " << p_b_cond << "},\n";
        jf << "        \"obs_enc_95\": {\"n_letters\": 95, \"n_within_field_steps\": 93, \"diff_p1\": " << o.enc95_p1
           << ", \"adj1\": " << o.enc95_adj1 << ", \"j_zero\": " << o.enc95_j0
           << ", \"binom_p_diff_p1\": " << p_e_p1
           << ", \"p_j0\": " << p_e_j0
           << ", \"combined_p_diff_p1_and_j0\": " << (p_e_p1 * p_e_j0)
           << ", \"exact_cond_p_diff_p1_and_j0\": " << p_e_cond << "},\n";
        jf << "        \"mc_exceedances\": {\n";
        for (int m = 0; m < 4; ++m) {
            jf << "          \"" << MODEL_NAMES[m] << "\": {"
               << "\"body92_diff_p1\": " << results[m].h_body_p1[vi]
               << ", \"body92_adj1\": " << results[m].h_body_a1[vi]
               << ", \"body92_diff_p1_and_j0\": " << results[m].h_body_p1_j0[vi]
               << ", \"enc95_diff_p1\": " << results[m].h_enc95_p1[vi]
               << ", \"enc95_adj1\": " << results[m].h_enc95_a1[vi]
               << ", \"enc95_diff_p1_and_j0\": " << results[m].h_enc95_p1_j0[vi]
               << "}" << (m < 3 ? "," : "") << "\n";
        }
        jf << "        }\n";
        jf << "      }" << (vi + 1 < h_vars.size() ? "," : "") << "\n";
    }
    jf << "    ]\n";
    jf << "  },\n";

    // Sept 29-30 section
    jf << "  \"sept29_30_ultimate_challenge\": {\n";
    jf << "    \"observed\": {\n";
    jf << "      \"BYQMZ_6229\": {\"N_letters\": 166, \"within5_rep\": " << w5_byqmz.first << ", \"within5_pairs\": " << w5_byqmz.second << ", \"lag14_rep\": " << m_byqmz.lag14_rep << ", \"lag14_pairs\": " << m_byqmz.lag14_pairs << "},\n";
    jf << "      \"FKQLZ_6230\": {\"N_letters\": 107, \"within5_rep\": " << w5_fkqlz.first << ", \"within5_pairs\": " << w5_fkqlz.second << ", \"lag14_rep\": " << m_fkqlz.lag14_rep << ", \"lag14_pairs\": " << m_fkqlz.lag14_pairs << "},\n";
    jf << "      \"XFEDT_6231\": {\"N_letters\": 97, \"within5_rep\": " << w5_xfedt.first << ", \"within5_pairs\": " << w5_xfedt.second << ", \"lag14_rep\": " << m_xfedt.lag14_rep << ", \"lag14_pairs\": " << m_xfedt.lag14_pairs << ", \"binom_p_lag14\": " << binom_tail_le(m_xfedt.lag14_rep, m_xfedt.lag14_pairs, 1.0/26.0) << "},\n";
    jf << "      \"QTXMA_2909\": {\"N_letters\": 155, \"within5_rep\": " << w5_qtxma.first << ", \"within5_pairs\": " << w5_qtxma.second << ", \"lag14_rep\": " << m_qtxma.lag14_rep << ", \"lag14_pairs\": " << m_qtxma.lag14_pairs << "},\n";
    jf << "      \"trio_within5\": {\"rep\": " << trio_w5_rep << ", \"pairs\": " << trio_w5_pairs << ", \"binom_p\": " << binom_tail_le(trio_w5_rep, trio_w5_pairs, 1.0/26.0) << ", \"exact_block_conv_p\": " << exact_trio_p << "},\n";
    jf << "      \"quad_within5\": {\"rep\": " << quad_w5_rep << ", \"pairs\": " << quad_w5_pairs << ", \"binom_p\": " << binom_tail_le(quad_w5_rep, quad_w5_pairs, 1.0/26.0) << ", \"exact_block_conv_p\": " << exact_quad_p << "},\n";
    jf << "      \"quad_lag14_same_vs_cross\": {\"same_5group_rep\": " << same_grp_rep << ", \"same_5group_pairs\": " << same_grp_pairs << ", \"same_5group_rate\": " << (double(same_grp_rep)/same_grp_pairs)
       << ", \"cross_5group_rep\": " << cross_grp_rep << ", \"cross_5group_pairs\": " << cross_grp_pairs << ", \"cross_5group_rate\": " << (double(cross_grp_rep)/cross_grp_pairs) << "},\n";
    jf << "      \"phase_shift_quad_mod5\": {";
    for (int off = 0; off < 5; ++off) {
        auto pr = phase_within5(quad_raws, off);
        jf << "\"offset_" << off << "\": {\"rep\": " << pr.first << ", \"pairs\": " << pr.second << ", \"rate\": " << (double(pr.first)/pr.second) << "}" << (off < 4 ? ", " : "");
    }
    jf << "}\n";
    jf << "    },\n";
    jf << "    \"mc_exceedances\": {\n";
    for (int m = 0; m < 4; ++m) {
        double mu = results[m].sum_quad_w5 / n_trials;
        double sd = std::sqrt(std::max(0.0, results[m].sum_quad_w5_sq / n_trials - mu * mu));
        jf << "      \"" << MODEL_NAMES[m] << "\": {"
           << "\"trio_w5_le\": " << results[m].trio_w5_le
           << ", \"quad_w5_le\": " << results[m].quad_w5_le
           << ", \"xfedt_w5_le\": " << results[m].xfedt_w5_le
           << ", \"xfedt_lag14_le\": " << results[m].xfedt_lag14_le
           << ", \"quad_w5_mean\": " << mu
           << ", \"quad_w5_sd\": " << sd
           << ", \"quad_w5_min_sim\": " << results[m].min_quad_w5
           << "}" << (m < 3 ? "," : "") << "\n";
    }
    jf << "    }\n";
    jf << "  },\n";

    // Batch C *3 section
    jf << "  \"batch_c_star3\": {\n";
    jf << "    \"observed\": {\n";
    jf << "      \"n_messages\": 7, \"N_total\": " << star3_N << ", \"n_contiguous_pairs\": " << star3_pairs
       << ", \"J_count\": " << star3_J
       << ", \"p_J_zero\": " << std::pow(25.0/26.0, star3_N)
       << ", \"adj1_26\": " << star3_adj1 << ", \"adj1_25_no_j\": " << star3_adj1_25
       << ", \"diff_p1\": " << star3_p1
       << ", \"binom_p_adj1_26\": " << binom_tail_ge(star3_adj1, star3_pairs, 50.0/676.0)
       << "\n    },\n";
    jf << "    \"mc_exceedances\": {\n";
    for (int m = 0; m < 4; ++m) {
        double mu = results[m].sum_star3_adj1 / n_trials;
        double sd = std::sqrt(std::max(0.0, results[m].sum_star3_adj1_sq / n_trials - mu * mu));
        jf << "      \"" << MODEL_NAMES[m] << "\": {"
           << "\"j_zero\": " << results[m].star3_j0
           << ", \"adj1_ge\": " << results[m].star3_adj1_ge
           << ", \"both_j0_and_adj1\": " << results[m].star3_both
           << ", \"adj1_mean\": " << mu
           << ", \"adj1_sd\": " << sd
           << ", \"adj1_max_sim\": " << results[m].max_star3_adj1
           << "}" << (m < 3 ? "," : "") << "\n";
    }
    jf << "    }\n";
    jf << "  },\n";

    // Histograms for Enigma I
    jf << "  \"histograms_enigma_i\": {\n";
    jf << "    \"h_body92_diff_p1\": [";
    for (int k = 0; k < 40; ++k) jf << results[0].hist_h92_p1[k] << (k < 39 ? "," : "");
    jf << "],\n    \"h_enc95_diff_p1\": [";
    for (int k = 0; k < 40; ++k) jf << results[0].hist_h95_p1[k] << (k < 39 ? "," : "");
    jf << "],\n    \"quad_within5_rep\": [";
    for (int k = 0; k < 120; ++k) jf << results[0].hist_quad_w5[k] << (k < 119 ? "," : "");
    jf << "],\n    \"star3_adj1\": [";
    for (int k = 0; k < 140; ++k) jf << results[0].hist_star3_adj1[k] << (k < 139 ? "," : "");
    jf << "]\n  }\n}\n";
    jf.close();
    if (!jf) {
        std::fprintf(stderr, "ERROR: Write failure on %s\n", out_json.c_str());
        return 1;
    }
    std::printf("Wrote %s\n", out_json.c_str());
    return 0;
}
