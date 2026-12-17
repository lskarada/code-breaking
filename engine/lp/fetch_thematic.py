#!/usr/bin/env python3
"""Fetch compact public-domain Cicada-thematic texts from Project Gutenberg (<25 MB total)."""

import os
import subprocess

OUT_DIR = "data/liber_primus/corpora"
os.makedirs(OUT_DIR, exist_ok=True)

# Curated Cicada-3301-relevant public-domain texts (all small plain-text files from Gutenberg)
TEXTS = {
    "blake_marriage_heaven_hell": "https://www.gutenberg.org/cache/epub/45315/pg45315.txt",
    "blake_songs_innocence_exp":  "https://www.gutenberg.org/cache/epub/1934/pg1934.txt",
    "blake_poems":                "https://www.gutenberg.org/cache/epub/574/pg574.txt",
    "mabinogion":                 "https://www.gutenberg.org/cache/epub/5160/pg5160.txt",
    "nietzsche_zarathustra":      "https://www.gutenberg.org/cache/epub/1998/pg1998.txt",
    "nietzsche_beyond_good_evil": "https://www.gutenberg.org/cache/epub/4363/pg4363.txt",
    "plato_republic":             "https://www.gutenberg.org/cache/epub/1497/pg1497.txt",
    "plato_symposium":            "https://www.gutenberg.org/cache/epub/1600/pg1600.txt",
    "emerson_essays_1":           "https://www.gutenberg.org/cache/epub/2944/pg2944.txt",
    "emerson_essays_2":           "https://www.gutenberg.org/cache/epub/2945/pg2945.txt",
    "tao_te_ching_legge":         "https://www.gutenberg.org/cache/epub/216/pg216.txt",
    "kjv_bible":                  "https://www.gutenberg.org/cache/epub/10/pg10.txt",
    "zen_gateless_gate":          "https://www.gutenberg.org/cache/epub/35562/pg35562.txt",
    "dhammapada":                 "https://www.gutenberg.org/cache/epub/2017/pg2017.txt",
    "kybalion":                   "https://www.gutenberg.org/cache/epub/14209/pg14209.txt",
    "art_of_war":                 "https://www.gutenberg.org/cache/epub/132/pg132.txt",
    "marcus_aurelius":            "https://www.gutenberg.org/cache/epub/2680/pg2680.txt",
    "beowulf":                    "https://www.gutenberg.org/cache/epub/16328/pg16328.txt",
    "poetic_edda":                "https://www.gutenberg.org/cache/epub/14726/pg14726.txt",
    "poe_gold_bug":               "https://www.gutenberg.org/cache/epub/2147/pg2147.txt",
    "gibran_prophet":             "https://www.gutenberg.org/cache/epub/58585/pg58585.txt",
    "alice_wonderland":           "https://www.gutenberg.org/cache/epub/11/pg11.txt",
    "dante_inferno":              "https://www.gutenberg.org/cache/epub/8800/pg8800.txt",
    "milton_paradise_lost":       "https://www.gutenberg.org/cache/epub/26/pg26.txt",
}

def main():
    total_bytes = 0
    ok = 0
    for name, url in TEXTS.items():
        dst = os.path.join(OUT_DIR, f"{name}.txt")
        if os.path.exists(dst) and os.path.getsize(dst) > 1000:
            sz = os.path.getsize(dst)
            total_bytes += sz
            ok += 1
            print(f"[cached] {name}: {sz:,} bytes")
            continue
        try:
            res = subprocess.run(
                ["curl", "-fsSL", "--max-time", "25", "-A", "Mozilla/5.0 (CodeBreaker-LP Research)", url, "-o", dst],
                capture_output=True, text=True
            )
            if res.returncode != 0 or not os.path.exists(dst):
                print(f"[err] {name}: curl exit {res.returncode} {res.stderr.strip()[:120]}")
                continue
            sz = os.path.getsize(dst)
            if sz < 500:
                os.remove(dst)
                print(f"[skip-small] {name}: {sz} bytes")
                continue
            total_bytes += sz
            ok += 1
            print(f"[ok] {name}: {sz:,} bytes")
        except Exception as e:
            print(f"[err] {name}: {e}")
    print(f"Downloaded/cached {ok}/{len(TEXTS)} texts, total {total_bytes/1e6:.2f} MB")

if __name__ == "__main__":
    main()
