"""Canonical pixel-verified visual transcription of ASF MAP CXXXVII doc. 666
(cc. 674r-674 bis v), Catalogue #2393 — Francesco Pandolfini (Vercelli, 6 & 8 Sept 1515,
five days before the Battle of Marignano) -> Otto di Pratica / copied directly for
Lorenzo de' Medici, Duke of Urbino.

STRICTLY NEUTRAL VISUAL TRANSCRIPTION:
Every token represents an ink glyph (or BASE^SUP superscripted glyph) verified directly
on the four native ASF IIIF folio scans (`2393_p1.jpg`..`2393_p4.jpg`) and zoomed strips
(`p1_intro`, `p1_b1..b4`, `p2_b1..b3`, `p2_bot`, `p3_blockA`, `p3_blockB`, `p4_top`,
`p4_postscript`). ZERO archival keys, ZERO Rosetta Stones, ZERO plaintext priors used.

Visual glyph inventory:
  CV syllable bases (taking vowel superscripts ^1..^5):
    2 (big sweeping-tail 2), 3, 4, 5 (flat-top 5), 6, 7 (barred 7), 8,
    9 (closed-loop 9), Z (flat-base small 2/Z), S (tall curved S),
    g, r, t, x, y
  Bare & special single/ligature glyphs:
    2, 3, 5, 6, 7, 8, y, c, d (small d), δ (tall hooked delta), φ (phi),
    p (long-tailed loop), w (w/pi), H (double-bar #/H geminator/LL), 0 (tall oval 0),
    Ω (omega), L (flat-foot L), f (tall hooked f), Δ (triangle), Γ (tall gamma-hook),
    F (capital F), M (capital M), α (crossed alpha), D (uncial D / D^n),
    c^n (round c with ^n), A^0 (lambda^0), B^0, T^m (T with superscript m),
    T^~ (T with wavy tilde), T^0, F^0, F^v, E, n, ψ, T, Z
  Numbered dotted nomenclators (gap-masked during char-LM solve, resolved by context):
    N_2 (.2.), N_4 (.4.), N_15 (.15.), N_20 (.20.), N_22 (.22.)
  Sentence-end flourish / Roman numeral gap tokens:
    STOP (A^0 o d / A^0 o d o), X (Roman numeral XXX)
"""

# ---------------------------------------------------------------------------
# FOLIO 1: c. 674r (6 Sept 1515, Vercelli) — 18 cipher lines (incl. °//° caret)
# ---------------------------------------------------------------------------
FOLIO_1_LINES = [
    # P1_L01 (end of clear line 7, right of "da v.s.")
    "A^0 3^3 y^5 7^4 S^4 H 2 D y^5 7^5",
    # P1_L02
    "x^2 2 7^5 8^2 7^4 3^3 N_2 w c S^5 x^4 M φ α 3 y 3^5 7^4 3 g^5 y 8^3 t^4 3^3 g^4 d r^2 N_4 y^3 y D N_2 M 5^1 8^5 7^4 7^4 r^2 x^1 8^3 2 t^4 w c S^5 x^4",
    # P1_L03
    "r^3 g^4 3^4 D y^3 t^2 3 H w X X X 3^4 c 6^5 6 r^5 8^2 α r^4 g^4 7^5 g^5 t^4 H 3 7^4 r^2 x^1 8^3 2 t^4 y^5 0 8^5 STOP",
    # P1_L04
    "w 2 6^2 6 r^2 3^5 7^4 3 H φ r^3 δ t^2 7^3 φ g^2 6 Ω 7^4 6^2 D t^1 2 g^4 F 3 y D E M 5^2 c 8^2 y^3 3^4 x^4 α Ω 7^2 g^5 d 5^3 3 6 r^4 y 8^4",
    # P1_L05
    "3^5 c 2^5 Δ 6^2 F 5^3 α r^1 3 3^2 D g^2 6 Ω 7^4 r^3 δ t^2 7^3 φ α g^3 3 3^3 6^5 d 5^5 F 6^3 3 2^4 y 9^5 t^4 6^2 Ω 7^5 n H 2 w y 8^4 y 3^4 7^4",
    # P1_L06 (short line ending paragraph)
    "5^4 δ x^3 2 x^5 g^4 7^3 8^5 STOP",
    # P1_L07
    "A^0 w c 2^5 Δ 6^2 3^4 c N_4 α B^0 r^3 7^3 Ω 7^5 φ 3^3 S^5 r^3 Ω 7^2 g^5 g^5 Γ w φ 7^3 S^5 Ω 7^2 2 2^3 y S^4 5^3 δ x^3 3 x^2 y 8^5 t^2",
    # P1_L08
    "3^5 Z^1 y^5 x^2 7^2 F r^3 3^3 2^4 g^5 L^5 3 y 3^5 7^4 3 H 3 g^2 0 8^5 3^3 Z^3 3 δ 7^5 6 A^0 w c r^3 δ t^2 7^4 4^3 3 y w 3 2^2 5^2 y^3 t^2 3 H w Ω 7^4",
    # P1_L09
    "6^5 7^4 D r^3 Ω 7^5 y y^4 7^3 6 r^3 c^n 2^4 d 8^2 t^1 5^4 7^2 3^3 Γ 2 5^3 t^3 3^3 3 d 5^4 F y^5 y 8^4 7^3 φ y^3 t^2 3 5^3 x^5 t^2 F 3 H 2 δ H w 2",
    # P1_L10
    "3 r^5 y 0 7^3 6 8^2 y^5 t^2 t^4 c Z^2 d 4^2 3^3 6^2 d 8^5 8^4 r^3 t^4 r^4 F φ 6 r^4 y 3^2 r^3 5^2 y 6 Ω 7^3 3 H 2 w y c^n Ω 7^2 T^0 r^3",
    # P1_L11
    "3^3 2^4 3 c 2^1 t^4 4^4 y 8^3 3^3 5^3 x^5 t^2 r^4 t^4 7^3 8^2 d t^2 w y 7^4 8^2 0 7^4 3^2 t^2 3 c 2^1 t^3 α M r^3 F^v E 3^4 5^2 y 6 Ω 7^5 t^4 c",
    # P1_L12
    "6^2 6^1 x^2 3^3 5^3 x^5 t^2 S^4 H 3 L 7^2 Δ 8^5 3^3 6 6^2 r^3 8^3 2 t^4 g^4 d r^2 3^4 c N_4 D r^1 3 r^3 δ t^2 7^3 3 6 6^4 7^5 g^5 A^0 6 8^5 y 3^2 w c 7^4",
    # P1_L13
    "3 Z^1 y^5 x^2 7^2 g^4 n H 2 t^2 3 T^m 3 c 2^1 t^3 5^5 y 3^5 8^3 3^4 H 3 2^3 0 8^5 3^3 5^3 x^5 t^2 y^5 0 H φ y 3^2 δ 7^5 y 3^3 6 r^3 5^4 2 f f φ d 8^4",
    # P1_L14
    "3 T^m F L 7^2 5^4 0 8^4 y 3^2 3^5 7^4 x^2 7^2 g^4 0 8^2 g^5 δ x^3 φ t t f F M r^4 y 3^2 r^3 3^3 6^2 w g^4 7^3 y^3 2^5 8^5 8^5 c 3^3 6 6^2 r^3 8^3 2 t^4 g^4 d r^2 3^4 c N_4",
    # P1_L15
    "7^3 Ω 7^5 δ 4^2 D T^m t^4 φ 7^4 6 8^5 8^2 F 5^5 7^5 g^3 δ x^3 8^2 F w y 3^3 δ t^5 8^2 STOP",
    # P1_L16
    "A^0 x^2 φ ψ φ d 2^3 8^2 3^4 N_20 r^3 3^3 2^4 Ω 7^2 g^5 d r^3 3 x^1 t^5 x^2 2^2 M 5^2 c 8^2 x^2 y 8^5 t^2 3^5 4^5 H φ 7^5 F Γ w φ 7^3",
    # P1_L17
    "w c 3^1 2^5 3^3 r^5 g^2 w 3 S^5 x^4 φ 3^4 c 8^1 0 8^2 3^4 0 x^5 7^5 8^2 α f 7^5 y 2^3 3 3 y 3^2 w y c^n 6^5 δ t^3 3 3^4 c Z^5 6 8^5 d 3^2",
    # P1_L18 (with bottom scribal caret °//° inserted at exact marked position!)
    "3^3 r^5 g^2 w 3 F 5^2 y r^3 δ t^2 7^4 3^3 3 p c Ω 7^4 0 F w c 4^4 t^4 7^5 x^4 D y^1 3^3 5^3 x^5 t^2 w y 3^4 0 8^2 x^2 2^2 3 c 2^5 Δ 6^2 3^4 N_20 α Γ 3 g^4 7^4 x^5 7^4 6 6^2 6 8^5",
]

# ---------------------------------------------------------------------------
# FOLIO 2: c. 674v (continuation of 6 Sept 1515 letter) — 13 cipher lines
# ---------------------------------------------------------------------------
FOLIO_2_LINES = [
    # P2_L01
    "3^4 H 2 3 0 2 d 3^2 7^5 4^3 2 t^5 8^2 3^3 6^5 6 r^5 8^3 w y 5^4 6^5 2^3 H 3 F α Γ 3 g^4 d t^4 x^5 8^2 8^5 x^4 c^n 0 x^1 r^3 2 t^4 A^0 3^2 g^4 d",
    # P2_L02
    "7^4 Z^4 r^3 α 8^1 0 8^2 2 δ H w w y 8^4 y 3^4 7^4 S^4 H 2 D t^4 r^5 7^5 r^4 δ p w 8^2 F r^4 x^5 2^2 r^5 g^1 6 y 8^2 c^n α x^5 x^1 y^4",
    # P2_L03
    "r^3 6^1 2 0 7^4 3^4 7^4 φ M Γ 3 7^5 F^0 3 c 2^1 t^2 A^0 x^4 c^n 3^3 8^3 2 t^3 D r^3 Ω 7^5 0 8^5 g^5 t^2 F D φ 7^5 t^2 r^1 8^4 L 7^2 5^4 6 r^4 T^0 D",
    # P2_L04
    "w 2 w y 8^4 y 3^2 3^3 0 Γ w t^4 6^1 2 r^5 α φ w c g^4 7^2 φ 7^5 t^2 x^4 r^2 H 2 6 0 7^3 L 8^4 A^0 N_4 y^1 6 r^3 2 Z x^3 4^5 8^2 3^5 7^4",
    # P2_L05
    "3 c 3^1 2^5 3^3 5^3 x^5 t^2 g^2 x^4 y 3^2 x^1 w 3 0 H φ L 8^5 d x^4 p t^2 6 8^5 8^2 3 Ω 7^4 y 8^5 2 S^5 7^5 y 8^5 5^3 x^5 f 7^5 y 0 Γ w 3^3",
    # P2_L06
    "7^4 y 3^3 8^5 A^0 p t^5 6^4 y r^3 2 t^4 3^3 S^5 y 8^5 5^3 x^5 f 7^5 y 0 Γ w F x^2 c^n 3^2 0 8^2 3^3 2^4 y 8^2 x^5 y 2^4 F p t^5 5^2 δ x^3 φ 3^3 r^5 y 4^1 φ 7^4 4^3 2",
    # P2_L07
    "N_4 6^5 4^5 6 r^3 N_20 t^4 5^2 2^4 y 8^2 5^3 x^5 6 2^1 3^3 2^3 2 φ 3^1 4^4 y 8^2 5^3 x^5 3^3 L 7^4 r^4 y 8^4 F w c 7^4 6 8^5 y 8^4 w y 3^1 3^4 w",
    # P2_L08
    "3 n H w w y g^5 7^3 φ 6^5 δ Γ φ A^0 D 3^4 6 r^3 x^2 7^2 S^5 7^5 y 8^5 5^3 x^5 6 2^1 3^3 x^5 n H 2 3^3 6^4 y r^3 2 t^4 α 6^2 8^4 d r^3 r^4 d",
    # P2_L09
    "g^3 7^4 3^3 x^2 7^2 w y r^1 3 3 f φ 3^3 A^0 c^n 5^4 6 8^2 D y^1 6 r^3 2 Z x^3 4^5 8^2 8^4 t^4 7^4 3^3 x^2 7^2 T 3 r^2 c 3^2 r^1 2 r^4 5^3 x^5 3 g^0",
    # P2_L10
    "3^3 6^5 2^4 F 4^1 φ d H 3 A^0 x^3 6^5 d 8^3 8^3 y^5 x^2 7^2 w c 4^2 r^2 t^2 δ 7^5 y 3^3 6 r^3 5^3 F 2 0^2 r^4 8^3 r^3 α r^1 3 3^2 t^2 c^n x^2 3 0 2 d 3^2",
    # P2_L11
    "6^2 6 r^5 t^4 δ 6 w 7^4 3^3 D w 2 5^3 7^3 5^4 0 8^2 3 c r^1 H φ 6 r^2 A^0 D S^5 y 8^3 8^5 N_20 r^3 Ω 7^2 g^5 t^2 3 c L 7^4 r^4 y 8^4 w y 5^3 x^5 t^2",
    # P2_L12
    "F D t^1 5^4 7^2 r^4 t^4 Ω 7^2 g^3 w y 2^5 Δ 6^2 g^2 6 Ω 7^4 r^3 δ t^2 7^3 φ x^2 6^2 6 r^2 t^2 c^n y^5 2^3 c 5^4 y 8^4 w y 8^4 y 3^4 7^4 α g^3 3",
    # P2_L13 (ends before clear text "Ne altro per la presente...")
    "5^3 x^5 t^2 3^5 w c S^5 x^4 r^3 Ω 7^2 g^2 3 6 r^4 y 8^4 STOP",
]

# ---------------------------------------------------------------------------
# FOLIO 3: c. 674 bis r (8 Sept 1515 postscript on Treaty of Gallarate) — 10 cipher lines
# ---------------------------------------------------------------------------
FOLIO_3_LINES = [
    # Block A (6 lines, directly after "...quello che particularmente farà lui.")
    # P3_L01
    "A^0 x^5 w Δ L 7^4 r^5 3^4 H 2 6 8^5 8^2 3^3 5^3 x^5 t^2 r^3 6^1 2",
    # P3_L02
    "2 7^5 5^5 w 3^3 7^4 φ ψ 6^4 3^3 8^5 F Γ 3 g^4 y 3^2 w c N_4 r^4 2^2 x^3 N_15 F x^3 N_20 5^3 α r^1 3 3^2 D Z",
    # P3_L03
    "S^4 6 8^2 3 n H 2 6^2 Ω 7^5 8^4 Δ L 8^5 7^4 x^5 w Δ L 7^4 r^5 3^4 c 7^4 3 5^4 3^3 t^5 6^2 x^3 F 3 c 2^1 t^3 w 2 w y 8^4 y 3^2",
    # P3_L04
    "3^3 2^2 x^2 7^2 D 2 c D T^m y^3 6^4 r^5 x^3 3^2 y 8^3 3^3 2^4 d x^4 r^4 y 3^2 t^4 r^1 8^5 5^5 x^2 7^2 7^3 2^4 d 2^5 7^4",
    # P3_L05
    "Z 3 r^2 c 3^3 3^3 r^4 w 5^4 r^3 x^3 N_22 D M 6^5 7^4 7^5 4^3 2 t^4 g^2 x^4 D g^2 δ x^3 t^2 y^5 7^4 p t^5 6 6^4 r^5",
    # P3_L06
    "8^5 x^4 T^~ y^5 7^4 S^5 c 0 f 7^1 0 8^2 A^0 x^2 φ ψ φ d 2^3 8^2 3^4 c 7^4 y^3 y 3^5 g^5 y 8^3 Γ φ 7^3 r^3 Ω 7^2 g^5 g^5 3 Z^3 t^5 6 2^2 A^0",
    # Block B (4 lines, directly after "...ne intenderanno il tutto per via di Piacenza.")
    # P3_L07
    "A^0 D g^2 6 Ω 7^4 r^3 δ t^2 7^3 φ g^4 d 7^5 n H 2 α x^5 2^2 6^3 3 3^4 H 3 x^4 0 8^4 7^5 3 c 3^1 2^5 3^3 5^3 x^5 t^2 φ r^1 8^2 y^5 0 8^2",
    # P3_L08
    "p y 6^5 d 8^3 8^2 5^2 c 8^2 3^4 Z^2 x^4 F r^4 x^1 w M x^2 g^2 δ x^3 3 3 0 H φ L 8^5 7^4 w 2 5^3 α r^1 3 3^2 D x^1 w",
    # P3_L09
    "y^5 2^3 c 5^4 y 8^4 Γ 3 Z^3 3 3 7^4 6 8^5 7^4 L 7^3 4^3 2 t^4 α p y 2^5 6 8^4 x^2 D w 2 Γ 2 x^4 0 8^2 S^5 x^4 6 0 7^3 g^4 p t^2 Γ 2 5^2 3^3 c^n 8^2",
    # P3_L10
    "S^4 M 6^5 2^4 3^4 7^3 5^5 7^4 STOP",
]

# ---------------------------------------------------------------------------
# FOLIO 4: c. 674 bis v (8 Sept 1515, courier "il Diavolaccio" + urgent
# "Suggellando la presente" breaking-news cipher!) — 8 cipher lines
# ---------------------------------------------------------------------------
FOLIO_4_LINES = [
    # Block A (3 lines at top of c. 674 bis v, directly before "Il Diavolaccio parte...")
    # P4_L01
    "3^3 g^5 y 8^3 φ 7^3 6^5 6 r^2 7^2 y S^3 2^3 d 2^5 2^3 y S^5 y 8^5 2^5 g^5 H w F φ r^1 8^2 3 g^3 r^5 8^2 α 2^4 d 8^2 D g^3 φ 7^5",
    # P4_L02
    "w c 3^1 2^5 3^3 δ Γ φ c d 7^3 3 D r^4 t^4 3 y 3^5 g^5 3 H 3 g^2 c 8^5 3^3 f 7^5 y 2^3 3 F 3^4 y^3 t^2 3 c L 7^4 r^4 y 8^4 M 6^2 6 r^1 8^2",
    # P4_L03
    "w y 8^4 y 3^4 7^4 x^5 2^5 g^5 r^5 6^5 d 8^3 2^1 x^5 7^4 STOP",
    # Block B (5 lines: "Suggellando la presente ho havuto lettere...")
    # P4_L04
    "3^3 p t^2 3 5^3 2^2 3^3 2^5 Δ 6^2 3^5 8^4 Γ w φ d r^4 7^5 3^2 t^3 6^2 F 3^5 t^2 8^3 8^3 3",
    # P4_L05
    "D x^2 3 0 H 2 d 3^2 φ 7^5 2^2 y 0 x^1 r^2 Ω 7^5 N_4 F x^3 N_20 F D x^3 6 6^5 δ t^2 x^3 c^n 3^2 0 8^2 3 x^3 2^3 α 3 y 3^5 d r^3",
    # P4_L06
    "3 7^3 p t^3 7^4 D x^3 N_20 r^4 t^4 φ 7^5 t^2 6^5 d 8^3 8^3 7^3 8^3 7^5 y 3^2 r^3 F D w c 2^5 Δ 6^2 3^4 c N_4 r^4 t^4 3 y 3^5 g^5 3 H 3 g^2 0 8^5",
    # P4_L07
    "3^3 x^2 3^3 F w y 3 c Ω 7^4 6 0 7^3 g^4 D x^2 2 7^5 8^2 7^4 3^4 c N_2 F w 2 M 6^5 d 8^3 5^2 3^3 S^3 α g^4 d r^2 w c N_4",
    # P4_L08
    "T^~ r^5 g^2 c^n 3^2 0 8^2 α y g^4 H w 7^4 α w 2 x^2 7^4 6 6^4 0 8^2 3 H 2 6^5 d x^5 7^4 D r^3 y^5",
]

ALL_FOLIOS = {
    "F1_674r": FOLIO_1_LINES,
    "F2_674v": FOLIO_2_LINES,
    "F3_674bis_r": FOLIO_3_LINES,
    "F4_674bis_v": FOLIO_4_LINES,
}
