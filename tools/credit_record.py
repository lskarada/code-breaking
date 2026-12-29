"""Refresh public attribution only. No project imports or research inputs."""
import argparse
import json
import re
from collections import Counter
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "https://cyphersolver.com/people/lskarada.html"
NOTES = "https://github.com/dbourdeau/cyphersolver/tree/main/targets/"
START, END = "<!-- credit-record:start -->", "<!-- credit-record:end -->"
ROLES = {"full": "Full", "partial": "Partial", "decoded": "Text not read", "check": "Independent check", "reuse": "Reuse credit"}
RIBBON_LABELS = {
    "target": "targets", "targets": "targets",
    "full solve": "full solves", "full solves": "full solves",
    "solution": "solutions", "solutions": "solutions",
    "check": "checks", "checks": "checks",
    "new cipher": "new ciphers", "new ciphers": "new ciphers",
    "transcription and identification": "transcriptions and identifications",
    "transcriptions and identifications": "transcriptions and identifications",
}
SLUG = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}"
LIMIT = 1_000_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def number(text):
    require(re.fullmatch(r"(?:[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3})", text),
            "Bad or missing public count")
    return int(text.replace(",", ""))


class Profile(HTMLParser):
    """Collect only the identity, rank card, summary ribbon and work list."""
    def __init__(self):
        super().__init__()
        self.values = {}
        self.rank_field = None
        self.group = None
        self.row = None
        self.rows = []
        self.capture = None
        self.in_summary = False
        self.in_wlt = False
        self.wle_depth = 0
        self.rkline_chunks = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        if tag == "h1":
            self.start(tag, "name")
        if tag == "aside" and "prank" in classes:
            self.group = "rank"
        if tag == "p" and "rkline" in classes:
            require(self.rkline_chunks is None, "Duplicate rank line")
            self.rkline_chunks = []
        if tag == "ul" and ("ribbon" in classes or {"wl", "cqueue"} <= classes or "wlist" in classes):
            if "ribbon" in classes:
                self.group = "counts"
            elif "wlist" in classes:
                self.group = "wlist"
            else:
                self.group = "entries"
        if self.group == "rank":
            if tag == "p":
                self.rank_field = next(iter(classes & {"rk-k", "rk-n", "rk-s"}), None)
                if self.rank_field in ("rk-k", "rk-n"):
                    self.start(tag, self.rank_field)
            if tag == "b" and self.rank_field == "rk-s":
                self.start(tag, "points")
        elif self.group in ("counts", "entries"):
            if tag == "li":
                self.row = {}
            if self.row is None:
                return
            if self.group == "counts" and tag in ("b", "span"):
                self.start(tag, tag)
            if self.group == "entries":
                if tag == "a":
                    require("href" not in self.row, "Multiple links in credit")
                    self.row["href"] = attrs.get("href") or ""
                if tag == "span" and "st" in classes:
                    require("status" not in self.row, "Duplicate status")
                    self.row["status"] = classes & {"solved", "partial", "na"}
                if tag == "span" and classes & {"t", "b"}:
                    self.start(tag, "title" if "t" in classes else "role")
        elif self.group == "wlist":
            if tag == "li":
                self.row = {"data_role": attrs.get("data-r") or "", "wle_chunks": []}
                self.in_summary = False
                self.in_wlt = False
                self.wle_depth = 0
            if self.row is None:
                return
            if tag == "summary":
                self.in_summary = True
            if not self.in_summary:
                return
            if tag == "span" and "wl-t" in classes:
                self.in_wlt = True
            if tag == "a" and self.in_wlt:
                require("href" not in self.row, "Multiple links in credit")
                self.row["href"] = attrs.get("href") or ""
                self.start(tag, "title")
            if tag == "small" and self.in_wlt:
                self.start(tag, "role")
            if tag == "span" and "wl-e" in classes:
                self.wle_depth = 1
            elif tag == "span" and self.wle_depth > 0:
                self.wle_depth += 1

    def start(self, tag, field):
        require(self.capture is None, "Nested profile field")
        self.capture = tag, field, []

    def handle_data(self, data):
        if self.rkline_chunks is not None:
            self.rkline_chunks.append(data)
        if self.wle_depth > 0 and self.row is not None:
            self.row["wle_chunks"].append(data)
        if self.capture:
            self.capture[2].append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.rkline_chunks is not None:
            text = " ".join("".join(self.rkline_chunks).split())
            self.rkline_chunks = None
            m = re.search(r"#([0-9,]+)\s+of\s+([0-9,]+)\s+by\s+points\s*[·•]\s*([0-9,]+)\s+points", text)
            require(m is not None, "Bad rank line")
            self.values["rk-n"] = "#" + m.group(1)
            self.values["rk-k"] = f"Rank among {m.group(2)} contributors"
            self.values["points"] = m.group(3)
        if self.capture and tag == self.capture[0]:
            _, key, chunks = self.capture
            self.capture = None
            target = self.values if self.row is None else self.row
            require(key not in target, "Duplicate profile field")
            target[key] = " ".join("".join(chunks).split())
        if self.group == "wlist" and self.row is not None:
            if tag == "span" and self.wle_depth > 0:
                self.wle_depth -= 1
            if tag == "span" and self.in_wlt and self.capture is None and "role" in self.row:
                self.in_wlt = False
            if tag == "summary":
                self.in_summary = False
        if tag == "li" and self.row is not None:
            if self.group == "entries":
                self.rows.append(self.row)
            elif self.group == "wlist":
                wle = " ".join("".join(self.row.pop("wle_chunks", [])).split()).lower()
                data_role = self.row.pop("data_role", "")
                data_roles = [r.strip().lower() for r in data_role.split("|") if r.strip()]
                text_roles = [r.strip().lower() for r in self.row.get("role", "").split(",") if r.strip()]
                if data_roles and text_roles:
                    require(data_roles == text_roles, "Inconsistent row role")
                self.row["roles"] = text_roles or data_roles
                if wle == "complete" or wle.startswith("complete"):
                    self.row["status"] = {"solved"}
                elif wle.startswith("partial"):
                    self.row["status"] = {"partial"}
                elif wle == "text not read":
                    self.row["status"] = {"unread"}
                else:
                    self.row["status"] = {"na"}
                self.rows.append(self.row)
            else:
                label = RIBBON_LABELS.get(self.row.get("span", "").lower())
                require(label is not None and label not in self.values, "Unknown or repeated profile count")
                self.values[label] = number(self.row.get("b", ""))
            self.row = None
        if (tag == "aside" and self.group == "rank") or (tag == "ul" and self.group != "rank"):
            self.group = None


def entry(row):
    href = row.get("href", "")
    match = re.fullmatch(f"({SLUG})[.]html", href) or re.fullmatch(re.escape(NOTES) + f"({SLUG})", href)
    require(match, "Unexpected record link")
    status = row.get("status")
    roles = row.get("roles") or ([row["role"].strip().lower()] if row.get("role") else [])
    if "solution" in roles or "new cipher with solution" in roles:
        if status == {"solved"}:
            kind = "full"
        elif status == {"partial"}:
            kind = "partial"
        elif status == {"unread"}:
            kind = "decoded"
        else:
            raise ValueError("Unrecognized credit type")
    elif "verification" in roles:
        kind = "check"
    elif "key or decipherment used" in roles:
        kind = "reuse"
    else:
        raise ValueError("Unrecognized credit type")
    return dict(slug=match[1], title=row.get("title", ""), role=kind,
                source="notes" if href.startswith(NOTES) else "page")


def validate(data):
    require(1 <= data["rank"] <= data["contributors"] and data["points"] >= 0,
            "Inconsistent public rank")
    rows = data["entries"]
    require(rows and len({r["slug"] for r in rows}) == len(rows), "Missing or duplicate credits")
    for r in rows:
        require(re.fullmatch(SLUG, r["slug"]) and r["source"] in ("page", "notes")
                and r["role"] in ROLES and 0 < len(r["title"]) <= 500
                and r["title"].isprintable(), "Invalid record")
    return Counter(r["role"] for r in rows)


def parse_profile(markup, name="Lance Skarada"):
    parser = Profile()
    parser.feed(markup)
    parser.close()
    values = parser.values
    require(not parser.capture and not parser.group and parser.row is None, "Truncated profile")
    require(values.get("name") == name, "Wrong profile")
    match = re.fullmatch(r"Rank among ([0-9,]+) contributors", values.get("rk-k", ""))
    rank = re.fullmatch(r"#([0-9,]+)", values.get("rk-n", ""))
    require(match and rank, "Missing rank")
    entries = [entry(row) for row in parser.rows]
    entries.sort(key=lambda r: (list(ROLES).index(r["role"]), r["slug"]))
    data = dict(rank=number(rank[1]), contributors=number(match[1]),
                points=number(values.get("points", "")), entries=entries)
    counts = validate(data)
    row_roles = [row.get("roles") or ([row["role"].strip().lower()] if row.get("role") else [])
                 for row in parser.rows]
    expected = {"targets": len(entries), "full solves": counts["full"],
                "solutions": counts["full"] + counts["partial"] + counts["decoded"],
                "checks": counts["check"]}
    if "new ciphers" in values:
        expected["new ciphers"] = sum(1 for rs in row_roles if any(r in ("new cipher", "new cipher with solution") for r in rs))
    if "transcriptions and identifications" in values:
        expected["transcriptions and identifications"] = sum(
            1 for rs in row_roles if any(r in ("transcription", "identification") for r in rs))
    require(all(values.get(k) == v for k, v in expected.items()), "Credit totals disagree")
    return data


def render(readme, data):
    counts = validate(data)
    require(readme.count(START) == readme.count(END) == 1 and readme.index(START) < readme.index(END),
            "Missing or repeated README boundary")
    updated = date.fromisoformat(data["updated"])
    summary_parts = [f'**{counts["full"]} full**', f'**{counts["partial"]} partial**']
    if counts["decoded"]:
        summary_parts.append(f'{counts["decoded"]} decoded (text not read)')
    summary_parts.append(f'{counts["check"]} independent ' + ("check" if counts["check"] == 1 else "checks"))
    summary_parts.append(f'{counts["reuse"]} reuse ' + ("credit" if counts["reuse"] == 1 else "credits"))
    lines = [START, "", f'**#{data["rank"]:,} of {data["contributors"]:,}** on CypherSolver · '
             f'**{data["points"]:,} points** · Snapshot {updated} UTC', "",
             " · ".join(summary_parts), "",
             "| Historical record | Credit |", "| --- | --- |"]
    for row in data["entries"]:
        if row["role"] not in ("full", "partial", "decoded"):
            continue
        # Encode markup delimiters, including pipes, raw HTML and mentions.
        title = "".join(c if c.isalnum() or c in " ,.?()-’" else f"&#{ord(c)};" for c in row["title"])
        url = (f'https://cyphersolver.com/{row["slug"]}.html' if row["source"] == "page" else PROFILE)
        lines.append(f'| [{title}]({url}) | {ROLES[row["role"]]} |')
    lines.extend(["", END])
    return readme.split(START)[0] + "\n".join(lines) + readme.split(END)[1]


def refresh(root, markup, today):
    path = root / "docs/credits.json"
    readme = root / "README.md"
    current = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    data = parse_profile(markup)
    if current:
        validate(current)
        old = {r["slug"] for r in current["entries"]}
        require(old <= {r["slug"] for r in data["entries"]}, "A credit disappeared. Review upstream.")
        if data == {k: v for k, v in current.items() if k != "updated"}:
            today = current["updated"]
        require(today >= current["updated"], "Backdated snapshot")
    data["updated"] = today
    original = readme.read_text(encoding="utf-8")
    updated = render(original, data)
    if data != current:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if original != updated:
        readme.write_text(updated, encoding="utf-8")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--refresh", action="store_true", help="Check the public profile and update the snapshot")
    if args.parse_args().refresh:
        with urlopen(PROFILE, timeout=25) as response:
            require(response.status == 200 and response.url == PROFILE, "Profile unavailable")
            body = response.read(LIMIT + 1)
        require(len(body) <= LIMIT, "Oversize profile")
        refresh(ROOT, body.decode("utf-8"), datetime.now(timezone.utc).date().isoformat())
    current = (ROOT / "README.md").read_text(encoding="utf-8")
    data = json.loads((ROOT / "docs/credits.json").read_text(encoding="utf-8"))
    require(render(current, data) == current, "README credit record differs from snapshot")
    print(f'Credit record verified. {len(data["entries"])} entries, last change {data["updated"]} UTC.')


if __name__ == "__main__":
    main()
