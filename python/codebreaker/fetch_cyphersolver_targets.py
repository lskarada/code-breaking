"""Fetch lightweight text/JSON/MD files (skipping images/PDFs) from specific dbourdeau/cyphersolver target folders."""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import List

TEXT_EXTS = {".txt", ".json", ".md", ".csv", ".tsv", ".atf", ".dat"}
MAX_FILE_BYTES = 500_000


def curl_bytes(url: str, timeout: int = 25) -> bytes:
    proc = subprocess.run(
        ["/usr/bin/curl", "-fsSL", "--max-time", str(timeout), "-A", "CodeBreaker/0.1", url],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="ignore").strip() or f"curl rc={proc.returncode}")
    return proc.stdout


def fetch_target_dir(slug: str, out_root: Path) -> List[str]:
    api_url = f"https://api.github.com/repos/dbourdeau/cyphersolver/contents/targets/{slug}"
    entries = json.loads(curl_bytes(api_url).decode("utf-8"))
    tdir = out_root / slug
    tdir.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []
    for item in entries:
        if item.get("type") != "file":
            continue
        name = item.get("name", "")
        size = int(item.get("size", 0))
        ext = Path(name).suffix.lower()
        if ext not in TEXT_EXTS or size > MAX_FILE_BYTES:
            continue
        dest = tdir / name
        if dest.exists() and dest.stat().st_size == size:
            saved.append(f"{name} (cached)")
            continue
        dl_url = item.get("download_url")
        if not dl_url:
            continue
        data = curl_bytes(dl_url)
        dest.write_bytes(data)
        saved.append(f"{name} ({len(data)}B)")
        time.sleep(0.15)
    return saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch lightweight text/JSON target files from dbourdeau/cyphersolver.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/cyphersolver/targets"))
    parser.add_argument("slugs", nargs="+")
    args = parser.parse_args()

    for slug in args.slugs:
        try:
            files = fetch_target_dir(slug, args.out_dir)
            print(f"[ok] {slug}: {', '.join(files) if files else '(no small text files)'}")
        except Exception as exc:
            print(f"[err] {slug}: {exc}")
        time.sleep(0.25)


if __name__ == "__main__":
    main()
