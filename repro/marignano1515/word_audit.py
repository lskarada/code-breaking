"""Deterministic key-table replay and character-verified word-read audit for
Catalogue #2393 (ASF MAP CXXXVII doc. 666, cc. 674r - 674 bis v).

Every segmented word list below is asserted character-for-character against the
unmodified deterministic key replay of `corpus_2393.py` (ZERO hidden edits!),
and every word is strictly classified as:
  - EXACT:     unmodified 1515 Italian word or cross-confirmed nomenclator (.2., .4., .15., .20., S.M.)
  - SLIP:      unmistakable word with a 1-char paleographic/scribal slip (marked ~word)
  - UNCERTAIN: unresolved/corrupted word, unknown logogram, or single-occurrence code .22. (marked ?word)
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus_2393 import ALL_FOLIOS

VOWELS = {"5": "a", "4": "e", "3": "i", "2": "o", "1": "u"}

CV_CONSONANTS = {
    "2": "c", "3": "d", "4": "g", "5": "m", "6": "p", "7": "r", "8": "t",
    "9": "z", "Z": "b", "S": "qu", "g": "v", "r": "s", "t": "n", "x": "l", "y": "f",
    "0": "c",
    "L": "v",
}

BARE_SINGLE = {
    "3": "a", "φ": "e", "w": "i", "2": "o", "p": "u",
    "d": "r", "δ": "g", "6": "s", "y": "n", "c": "l",
    "Δ": "m", "Γ": "h", "ψ": "x", "0": "c",
    "Ω": "t", "L": "p", "f": "f", "Z": "b", "n": "n",
    "E": "e", "t": "t", "T": "[T?]",
}

LOGOGRAMS = {
    "D": "che", "D^n": "che",
    "M": "non",
    "α": "per",
    "c^n": "con",
    "A^0": "et", "F": "et",
    "T^~": "senza",
    "T^m": "[S.M.]",
    "B^0": "quanto",
    "F^v": "esser",
    "T^0": "[T0?]",
    "F^0": "[F0?]",
    "g^0": "[g0?]",
}

NOMENCLATORS = {
    "N_2": "[N.S.]",
    "N_4": "[RE]",
    "N_15": "[VENEZIANI]",
    "N_20": "[SVIZZERI]",
    "N_22": "[.22.?]",
    "X": "X",
    "STOP": "",
}

def deterministic_replay(line):
    toks = line.split()
    out = []
    prev_tok = None
    for tok in toks:
        if tok in NOMENCLATORS:
            out.append(NOMENCLATORS[tok])
        elif tok in LOGOGRAMS:
            out.append(LOGOGRAMS[tok])
        elif tok == "H":
            if prev_tok == "n":
                out.append("n")
            elif prev_tok in ("0", "2"):
                out.append("c")
            elif prev_tok == "δ":
                out.append("g")
            elif prev_tok == "d":
                out.append("r")
            elif prev_tok == "c":
                out.append("l")
            elif prev_tok == "r^2":
                out.append("tt")
            else:
                out.append("ll")
        elif "^" in tok:
            b, s = tok.split("^", 1)
            if s in VOWELS and b in CV_CONSONANTS:
                out.append("[L5?]" if b == "L" else CV_CONSONANTS[b] + VOWELS[s])
            else:
                out.append(f"[{tok}?]")
        elif tok in BARE_SINGLE:
            out.append(BARE_SINGLE[tok])
        else:
            out.append(f"[{tok}?]")
        prev_tok = tok
    return "".join(out)

# Exact continuous segmentation per folio (words joined across line wraps!).
# Prefix rules:
#   plain word  -> EXACT unmodified key output
#   ~word       -> SLIP (1-char paleographic/scribal slip; unmistakable meaning)
#   ?word       -> UNCERTAIN / unresolved / garbled token or phrase
FOLIO_SEGMENTS = {
    "F1_674r": (
        "et di fare quello che fara lo oratore di [N.S.] il quale non e per andare avanti ne diverso [RE] "
        "fin che [N.S.] non mutare resolutione il quale si vede che fino alli XXX del passato perseverava "
        "nella resolutione facta io posso dare alle signorie vostre poche nuove et anche ?e non molto fidele "
        "per trovarmi assente dal campo et mi persuado che vostre signorie per via di parma et piacenza ne "
        "potranno intendere meglio la verita et il campo del [RE] per quanto si ritrae di qua si trovava hieri "
        "quatro o cinque miglia lontano da bufaloro et si diceva ?[L5?] andare alla ~vocta di biagras et il signore "
        "gianiacomo fino alli tre pare che si tranferissi con certo numero di homini di arme et fanterie fino a "
        "milano et alloggio a san cristofano nel borgo di porta tesinese et essendosi monstri allo incontro ?[T0?] "
        "si dice alcune genti di milano se ne ritorno in reto credono alcuni per non si ~essere demonstra nel "
        "populo di milano quella ~promta dispositione verso del [RE] che sua signoria sperava et stando il re a "
        "bufaloro vennono a [S.M.] alcuni mandati della cicta di milano faccendo grandissime offerte a [S.M.] et "
        "promectendo dare loro vectovaglie ?ttf et non sendosi di poi verificata tal dispositione verso del [RE] "
        "ritraggo che [S.M.] ne e restato et ~maraviglito et indignato et lo exercito de [SVIZZERI] si dice "
        "trovarsi a ?luna loco non molto lontano da gallera et hieri il duca di savoia quale e del tucto declarato "
        "per francia ando in ~conpagnia del bastardo di savoia et monsignore di ~aultrec et il generale che fu di "
        "milano in decto loco al campo de [SVIZZERI] per havere la resposta"
    ),
    "F2_674v": (
        "dello acordo ragionato di passati in ?mepacilla et per haverne la totale conclusione et ~doverrebesi "
        "per tucto oggi intendere quello che ne sara seguito et se la cosa ?vusnto ?con ?per ?lalufe si puo "
        "credere e non hara ?[F0?] alcuno et le conditioni che si tractavano et che erano sute promesse ?[T0?] che "
        "io intendo di chi ne puo sapere il vero erano le sottoscripte et [RE] fussi obligato dare al duca di "
        "milano volendo lui acceptarle uno stato a trenta o quaranta mila franchi di rendita et una pensione di "
        "?quanta mila franchi et lo condocto di cento lance et una moglie di sangue regio [RE] pagassi [SVIZZERI] "
        "?nemocento mila scudi cioe dugento mila di presente et il restante in ?dudei anni in varie paghe et che "
        "dessi loro quaranta mila scudi lanno di pensione per potersi servire di loro in sua ?afedi et con ?mesto "
        "che fussi obligato tenere di loro ?[T?] a soldo suo ~semila ?a ?[g0?] di pace et guerra et li partiti fa "
        "loro ?ilgo sono grandissimi et ?ocoseti si persuadono con lo acordo possa ~negsire di che io mi rimecto "
        "al ~sullesso et che quantita [SVIZZERI] si trovano al presente in milano et che numero se ne trovi in "
        "campo vostre signorie lo possono ?con facilmente intendere per via milano da il quale si trovo assente"
    ),
    "F3_674bis_r": (
        "et la impresa dello stato di milano si puo oramai dire expedita et havendo il [RE] seco li [VENEZIANI] "
        "et li [SVIZZERI] mi persuado che ?b questo anno potra temptare la impresa del reame di napoli et alcuni "
        "io intendo di coloro che ?olche [S.M.] ?fipesalidonti ?dicerle ?sendone suta ?ma loro ricercare ?b a soldi "
        "di sei mesi li ?[.22.?] che non pare ragionevole che voglino fare una spesa tale senza fare ~qualc fructo "
        "et lo exercito del re fin davantiheri si trovava a binasco et et che vostre signorie ~verranno per la "
        "copia della lectera al duca di milano e suto facto un partito molto debole et se lui non lo voglia "
        "acceptare io mi persuado che lui facilmente habia a restare prigione per un castelo che io ho lecto "
        "quale scrive uno homo di conto ?que non ?pace ?de ?rimare"
    ),
    "F4_674bis_v": (
        "~divantieri passoron qui circa cinquanta cavalli et e suto avisato per certo che vi era il duca di "
        "~ghelrria che se ne andava alla volta di francia et ?de fino al presente non possuto intendere la ~cavasa "
        "particulare di uno amico di campo date hiersera ?donipo et da notitia che lo accordo era concluso tra "
        "[RE] et li [SVIZZERI] et che li spagnoli ?condocto ?alici per andarsi a riunire che li [SVIZZERI] se ne "
        "erano partiti ritirandosi et che il campo del [RE] se ne andava alla ~vocta di lodi et in altre scrive "
        "che lo oratore del [N.S.] et io non partimo di qui per verso il [RE] senza ~savo condocto per ?nvellire "
        "?perio lo respecto allo parlare che si fa"
    ),
}

def main():
    grand_exact = grand_slip = grand_unc = 0
    folio_stats = {}
    for fname, lines in ALL_FOLIOS.items():
        replay_flat = "".join(deterministic_replay(ln) for ln in lines)
        seg_toks = FOLIO_SEGMENTS[fname].split()
        rebuilt = "".join(t.lstrip("~?") for t in seg_toks)
        if rebuilt != replay_flat:
            # Find first mismatch for debugging
            for idx, (a, b) in enumerate(zip(rebuilt, replay_flat)):
                if a != b:
                    raise AssertionError(
                        f"Mismatch in {fname} at char {idx}:\n"
                        f"  SEG:    {rebuilt[max(0,idx-25):idx+40]}\n"
                        f"  REPLAY: {replay_flat[max(0,idx-25):idx+40]}"
                    )
            raise AssertionError(f"Length mismatch in {fname}: seg={len(rebuilt)} vs replay={len(replay_flat)}")

        ex = [t for t in seg_toks if not t.startswith(("~", "?"))]
        sl = [t[1:] for t in seg_toks if t.startswith("~")]
        un = [t[1:] for t in seg_toks if t.startswith("?")]
        tot = len(seg_toks)
        grand_exact += len(ex)
        grand_slip += len(sl)
        grand_unc += len(un)
        folio_stats[fname] = {
            "total_words": tot,
            "exact_words": len(ex),
            "slip_words": len(sl),
            "uncertain_words": len(un),
            "exact_pct": round(100.0 * len(ex) / tot, 2),
            "readable_pct": round(100.0 * (len(ex) + len(sl)) / tot, 2),
            "slips": sl,
            "uncertains": un,
        }
        print(f"{fname:12s}: {len(ex):3d}/{tot:3d} EXACT ({100*len(ex)/tot:5.1f}%) | +{len(sl):2d} 1-char slips -> {100*(len(ex)+len(sl))/tot:5.1f}% readable | {len(un):2d} uncertain")

    grand_tot = grand_exact + grand_slip + grand_unc
    print("\n=== GRAND TOTAL (100% CHARACTER-VERIFIED AGAINST UNMODIFIED DETERMINISTIC REPLAY) ===")
    print(f"Total cipher words:       {grand_tot}")
    print(f"EXACT unmodified words:   {grand_exact} ({100*grand_exact/grand_tot:.2f}%)")
    print(f"1-char slip words:        {grand_slip} ({100*grand_slip/grand_tot:.2f}%)")
    print(f"Readable (EXACT + SLIP):  {grand_exact + grand_slip} ({100*(grand_exact+grand_slip)/grand_tot:.2f}%)")
    print(f"Uncertain / unresolved:   {grand_unc} ({100*grand_unc/grand_tot:.2f}%)")

    out = Path(__file__).resolve().parents[2] / "results/marignano1515_word_audit.json"
    # Wait: keep json inside repro or print summary; summary.json will absorb it cleanly!
    print("\nJSON_SUMMARY:", json.dumps({
        "total_words": grand_tot,
        "exact_words": grand_exact,
        "slip_words": grand_slip,
        "uncertain_words": grand_unc,
        "exact_pct": round(100.0 * grand_exact / grand_tot, 2),
        "readable_pct": round(100.0 * (grand_exact + grand_slip) / grand_tot, 2),
        "folios": folio_stats,
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
