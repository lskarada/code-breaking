"""Download verified public-domain Project Gutenberg historical corpora (~1-3 MB/lang)
and compile upgraded .ngm language models.

Automatically strips Project Gutenberg English header/footer boilerplate so non-English
models are never contaminated by English license text.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Tuple

from .ngram_builder import build_from_file

# Curated Early Modern / Classical historical prose IDs on Project Gutenberg
CURATED_BOOKS: Dict[str, List[Tuple[int, str]]] = {
    "en": [
        (3600, "Montaigne_Essays_Cotton_1685"),
        (5500, "Bacon_Advancement_of_Learning_1605"),
    ],
    "fr": [
        (48529, "Montaigne_Essais_1595_T1"),
        (56054, "Dumas_Trois_Mousquetaires_T1"),
    ],
    "it": [
        (45334, "Manzoni_Promessi_Sposi"),
        (1012, "Dante_Divina_Commedia_IT"),
    ],
    "la": [
        (218, "Caesar_De_Bello_Gallico_1_4"),
        (226, "Cicero_Orationes"),
    ],
    "de": [
        (2407, "Goethe_Werther_1"),
        (2408, "Goethe_Werther_2"),
        (47804, "Schiller_Die_Raeuber"),
        (21000, "Goethe_Faust_1"),
    ],
    "es": [
        (2000, "Cervantes_Don_Quijote_1605"),
    ],
}

GUTENDEX_FALLBACK_LANGS = {"it", "la", "de", "fr"}


def strip_gutenberg_boilerplate(raw: str) -> Tuple[str, str]:
    """Strip Gutenberg header/footer and return (clean_body, detected_language_header)."""
    lang_match = re.search(r"^Language:\s*(.+)$", raw[:6000], flags=re.MULTILINE | re.IGNORECASE)
    lang_hdr = lang_match.group(1).strip() if lang_match else "unknown"

    start_re = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.IGNORECASE)
    end_re = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*", re.IGNORECASE)

    m_start = start_re.search(raw)
    body = raw[m_start.end() :] if m_start else raw
    m_end = end_re.search(body)
    if m_end:
        body = body[: m_end.start()]
    return body.strip(), lang_hdr


def fetch_url_text(url: str, timeout: int = 25) -> str:
    proc = subprocess.run(
        [
            "/usr/bin/curl",
            "-fsSL",
            "--max-time",
            str(timeout),
            "-A",
            "CodeBreaker/0.1 (historical-cryptanalysis-research)",
            url,
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="ignore").strip() or f"curl rc={proc.returncode}")
    data = proc.stdout
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1", errors="ignore")


def download_gutenberg_book(book_id: int, dest: Path) -> Tuple[bool, str, int]:
    if dest.exists() and dest.stat().st_size > 20000:
        body = dest.read_text(encoding="utf-8", errors="ignore")
        return True, "cached", len(body)

    urls = [
        f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt",
        f"https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt",
        f"https://www.gutenberg.org/files/{book_id}/{book_id}.txt",
    ]
    last_err = ""
    for url in urls:
        try:
            raw = fetch_url_text(url)
            body, lang_hdr = strip_gutenberg_boilerplate(raw)
            if len(body) < 10000:
                last_err = f"body too short ({len(body)} chars)"
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding="utf-8")
            return True, lang_hdr, len(body)
        except Exception as exc:
            last_err = str(exc)
    return False, last_err, 0


def expected_lang_ok(lang_code: str, lang_hdr: str) -> bool:
    if lang_hdr == "cached" or lang_hdr == "unknown":
        return True
    lh = lang_hdr.lower()
    mapping = {
        "en": ("english",),
        "fr": ("french", "français"),
        "it": ("italian", "italiano"),
        "la": ("latin",),
        "de": ("german", "deutsch"),
        "es": ("spanish", "español"),
    }
    return any(tok in lh for tok in mapping.get(lang_code, ()))


def fetch_gutendex_extra(lang_code: str, out_dir: Path, target_chars: int = 800_000, current_chars: int = 0) -> List[Path]:
    """If curated books gave less than target_chars, query Gutendex for 1-2 extra verified books."""
    added: List[Path] = []
    if current_chars >= target_chars:
        return added
    try:
        data = json.loads(fetch_url_text(f"https://gutendex.com/books/?languages={lang_code}", timeout=20))
    except Exception as exc:
        print(f"  [warn] gutendex fallback for {lang_code} failed: {exc}")
        return added
    for book in data.get("results", []):
        if current_chars >= target_chars:
            break
        bid = book.get("id")
        if not bid or any(bid == x[0] for x in CURATED_BOOKS.get(lang_code, [])):
            continue
        dest = out_dir / lang_code / f"pg{bid}_extra.txt"
        ok, lhdr, nch = download_gutenberg_book(int(bid), dest)
        if ok and expected_lang_ok(lang_code, lhdr) and nch >= 60000:
            added.append(dest)
            current_chars += nch
            print(f"  [extra] {lang_code} pg{bid} ({book.get('title','')[:40]}): {nch:,} chars ({lhdr})")
        elif dest.exists() and not expected_lang_ok(lang_code, lhdr):
            dest.unlink(missing_ok=True)
        time.sleep(0.3)
    return added


def fetch_all(corpora_dir: Path, models_dir: Path, compile_models: bool = True) -> None:
    gut_dir = corpora_dir / "gutenberg"
    gut_dir.mkdir(parents=True, exist_ok=True)

    for lang, books in CURATED_BOOKS.items():
        print(f"\n=== Fetching {lang.upper()} historical corpus ===")
        lang_files: List[Path] = []
        total_chars = 0
        # Always include our clean local seed prose too
        seed_file = corpora_dir / f"{lang}.txt"
        if seed_file.exists():
            lang_files.append(seed_file)
            total_chars += seed_file.stat().st_size

        for bid, slug in books:
            dest = gut_dir / lang / f"pg{bid}_{slug}.txt"
            ok, lhdr, nch = download_gutenberg_book(bid, dest)
            if ok and expected_lang_ok(lang, lhdr):
                lang_files.append(dest)
                total_chars += nch
                print(f"  [ok] pg{bid} ({slug}): {nch:,} chars (header: {lhdr})")
            else:
                print(f"  [skip] pg{bid} ({slug}): ok={ok} header={lhdr}")
                if dest.exists() and not expected_lang_ok(lang, lhdr):
                    dest.unlink(missing_ok=True)
            time.sleep(0.3)

        if lang in GUTENDEX_FALLBACK_LANGS and total_chars < 650_000:
            extra = fetch_gutendex_extra(lang, gut_dir, target_chars=800_000, current_chars=total_chars)
            lang_files.extend(extra)

        # Concatenate into a clean combined corpus file (capped at 3.5 MB to keep storage tiny!)
        combined_path = gut_dir / f"{lang}_combined.txt"
        chunks: List[str] = []
        cap = 3_500_000
        acc = 0
        for p in lang_files:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if acc + len(txt) > cap:
                txt = txt[: max(0, cap - acc)]
            chunks.append(txt)
            acc += len(txt)
            if acc >= cap:
                break
        combined_path.write_text("\n\n".join(chunks), encoding="utf-8")
        print(f"  -> Combined {lang}_combined.txt: {acc:,} chars ({acc/1e6:.2f} MB)")

        if compile_models and acc > 50000:
            m26 = build_from_file(combined_path, models_dir / f"{lang}_26.ngm", lang=lang, alpha_size=26)
            print(f"  -> Compiled models/{lang}_26.ngm: tokens={m26['tokens_trained']:,} mean_lp={m26['mean_char_lp']:.3f}")
            if lang in ("en", "la", "fr", "it", "de"):
                m25 = build_from_file(combined_path, models_dir / f"{lang}_25.ngm", lang=lang, alpha_size=25, fold_ij=True)
                print(f"  -> Compiled models/{lang}_25.ngm: tokens={m25['tokens_trained']:,} mean_lp={m25['mean_char_lp']:.3f}")


def compile_cached(corpora_dir: Path, models_dir: Path) -> None:
    """Re-combine all cached Gutenberg books on disk and compile .ngm models offline."""
    gut_dir = corpora_dir / "gutenberg"
    for lang in CURATED_BOOKS:
        lang_files: List[Path] = []
        seed_file = corpora_dir / f"{lang}.txt"
        if seed_file.exists():
            lang_files.append(seed_file)
        ldir = gut_dir / lang
        if ldir.exists():
            for p in sorted(ldir.glob("pg*.txt")):
                if p.stat().st_size > 10000:
                    lang_files.append(p)
        combined_path = gut_dir / f"{lang}_combined.txt"
        chunks: List[str] = []
        cap = 3_500_000
        acc = 0
        for p in lang_files:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if acc + len(txt) > cap:
                txt = txt[: max(0, cap - acc)]
            chunks.append(txt)
            acc += len(txt)
            if acc >= cap:
                break
        combined_path.write_text("\n\n".join(chunks), encoding="utf-8")
        m26 = build_from_file(combined_path, models_dir / f"{lang}_26.ngm", lang=lang, alpha_size=26)
        print(f"Built models/{lang}_26.ngm: tokens={m26['tokens_trained']:,} mean_lp={m26['mean_char_lp']:.3f} std={m26['std_char_lp']:.3f} ({len(lang_files)} files)")
        if lang in ("en", "la", "fr", "it", "de"):
            m25 = build_from_file(combined_path, models_dir / f"{lang}_25.ngm", lang=lang, alpha_size=25, fold_ij=True)
            print(f"Built models/{lang}_25.ngm: tokens={m25['tokens_trained']:,} mean_lp={m25['mean_char_lp']:.3f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Gutenberg historical corpora and compile upgraded .ngm models.")
    parser.add_argument("--corpora-dir", type=Path, default=Path("models/corpora"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--download-only", action="store_true")
    parser.add_argument("--compile-cached", action="store_true")
    args = parser.parse_args()
    if args.compile_cached:
        compile_cached(args.corpora_dir, args.models_dir)
    else:
        fetch_all(args.corpora_dir, args.models_dir, compile_models=not args.download_only)


if __name__ == "__main__":
    main()
