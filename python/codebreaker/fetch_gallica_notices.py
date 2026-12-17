"""Fetch Gallica BnF .texteBrut OCR for unattempted 1895-1906 French coded personal notices
indexed in Cyphersolver catalogue.json and extract the Petite correspondance blocks.
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

NOTICES = [
    (9646, "1895-01-13", "M. M.", "bpt6k556120v", ["sufjee", "osaplei", "M. M."]),
    (9647, "1895-01-19", "M.", "bpt6k5561264", ["osaplei", "Petite correspondance"]),
    (9648, "1895-05-11", "8.8.", "bpt6k556239x", ["rdChxvct", "pkdjh", "8.8."]),
    (9649, "1895-05-19", "8.8.", "bpt6k556247h", ["htjatidydjgh", "Epgsde", "8.8."]),
    (9650, "1895-06-08", "Ai ecrit", "bpt6k5562676", ["Ai écrit", "Petite correspondance"]),
    (9651, "1895-06-11", "B. B.", "bpt6k556270w", ["Tout à vous", "B. B."]),
    (9652, "1895-06-16", "Ktcto", "bpt6k556275s", ["Ktcto", "Voudrai"]),
    (9653, "1895-07-01", "AVAIS", "bpt6k5563015", ["AVAIS", "Petite correspondance"]),
    (9654, "1895-08-03", "T. F. 19", "bpt6k556355d", ["T. F.", "Petite correspondance"]),
    (9655, "1895-08-17", "8.8.", "bpt6k5563698", ["ipsdgt", "trgxkto", "8.8."]),
    (9656, "1895-03-23", "Bb.", "bpt6k556189b", ["Bb.", "Petite correspondance"]),
    (9657, "1895-05-04", "B. B.", "bpt6k5562328", ["Ecrire", "B. B."]),
    (9659, "1895-12-13", "L. 13", "bpt6k556518s", ["L. 13", "L 13", "Petite correspondance"]),
    (9660, "1896-01-13", "Ll3", "bpt6k556560g", ["Ll3", "L13", "Petite correspondance"]),
    (9661, "1897-05-21", "T TJLES", "bpt6k5570564", ["TJLES", "JULES", "Petite correspondance"]),
    (9662, "1897-05-23", "JULES", "bpt6k557058w", ["ejofs", "JULES"]),
    (10580, "1899-11-25", "V. B.", "bpt6k7622690h", ["V. B.", "Petite correspondance"]),
    (10582, "1906-02-01", "Ka Loupchic", "bpt6k7526033d", ["Loupchic", "Petite correspondance"]),
    (10583, "1906-02-10", "Ka Merci", "bpt6k75260372", ["Merci", "Petite correspondance"]),
]


def fetch_text(ark: str, out_file: Path) -> str:
    if out_file.exists() and out_file.stat().st_size > 1000:
        return out_file.read_text(encoding="utf-8", errors="ignore")
    url = f"https://gallica.bnf.fr/ark:/12148/{ark}.texteBrut"
    proc = subprocess.run(
        ["/usr/bin/curl", "-fsSL", "--max-time", "25", "-A", "CodeBreaker/0.1", url],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="ignore").strip() or f"rc={proc.returncode}")
    raw = proc.stdout.decode("utf-8", errors="ignore")
    # Strip HTML tags from Gallica texteBrut wrapper
    text = re.sub(r"<[^>]+>", "\n", raw)
    text = re.sub(r"\n{3,}", "\n\n", text)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(text, encoding="utf-8")
    return text


def extract_snippet(text: str, needles: list[str], radius: int = 450) -> str:
    low = text.lower()
    for n in needles:
        idx = low.find(n.lower())
        if idx >= 0:
            lo = max(0, idx - radius)
            hi = min(len(text), idx + radius + len(n))
            return text[lo:hi].strip()
    return ""


def main() -> None:
    out_dir = Path("data/gallica_notices")
    out_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    for cid, dt, tag, ark, needles in NOTICES:
        fp = out_dir / f"{cid}_{ark}.txt"
        try:
            txt = fetch_text(ark, fp)
            snip = extract_snippet(txt, needles)
            print(f"[ok] id={cid} ({dt} {tag}, {ark}): {len(txt):,}B | snippet_len={len(snip)}")
            extracted.append({"id": cid, "date": dt, "tag": tag, "ark": ark, "snippet": snip})
        except Exception as exc:
            print(f"[err] id={cid} ({ark}): {exc}")
        time.sleep(0.4)
    (out_dir / "extracted_notices.json").write_text(json.dumps(extracted, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(extracted)} notices to {out_dir / 'extracted_notices.json'}")


if __name__ == "__main__":
    main()
