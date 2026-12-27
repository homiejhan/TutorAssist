#!/usr/bin/env python3
"""
booktool.py — read the tutor's textbooks and subject maps while writing lessons.

The textbooks' text lives as one .txt per book (pdftotext -layout output, pages
separated by form feeds), so page N of the PDF is chunk N of the file. The maps
(maps/default/*.json) say which topics exist; the book links (maps/books/*.json)
say which printed section of which book teaches each topic, and on which PDF page
that section starts.

Commands
  booktool.py topic ID [ID …]        topic card: title, scope, prereqs, aliases, map/unit,
                                     College Board code (when known) and every textbook
                                     section that teaches it, with page ranges
  booktool.py section KEY NUM        the text of one section (e.g. `section Holt-A1 7-4`,
                                     `section Jacobs-Geo "Ch. 7 L. 6"`, `section Demana-Calc 5.2`);
                                     --max N caps the pages printed (default 6)
  booktool.py pages KEY FROM [TO]    raw page text (PDF page numbers)
  booktool.py grep KEY "phrase"      pages containing the phrase, with context (-C chars)
  booktool.py outline MAP            every unit and topic of a map, in order
  booktool.py ced MAP                the College Board topic list the map is checked against
  booktool.py books                  the books available as text, with page counts

Environment: BOOKTEXT (folder of KEY.txt files), MAPS (the maps folder holding default/ and
books/), CED (folder of ced JSON files). Defaults fit the database-building workspace.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import BOOKTEXT, MAPS  # noqa: E402
CED = Path(os.environ.get("CED", HERE / "ced"))

_page_cache = {}


def book_pages(key: str) -> list:
    if key not in _page_cache:
        f = BOOKTEXT / f"{key}.txt"
        if not f.exists():
            sys.exit(f"no text for book {key!r} (looked for {f}); books with text: "
                     + ", ".join(sorted(p.stem for p in BOOKTEXT.glob('*.txt'))))
        _page_cache[key] = f.read_text(encoding="utf-8", errors="replace").split("\f")
    return _page_cache[key]


def load_maps() -> dict:
    maps = {}
    for f in sorted((MAPS / "default").glob("*.json")):
        m = json.load(open(f))
        maps[m["id"]] = m
    return maps


def load_books() -> dict:
    books = {}
    for f in sorted((MAPS / "books").glob("*.json")):
        b = json.load(open(f))
        books[b["key"]] = b
    return books


def all_topics(maps: dict) -> dict:
    """id -> (topic dict, map id, unit index, unit title). Topics are defined once; other
    maps list them by id (a bare string)."""
    out = {}
    for mid, m in maps.items():
        for ui, u in enumerate(m["units"], 1):
            for t in u["topics"]:
                if isinstance(t, dict):
                    out.setdefault(t["id"], (t, mid, ui, u["title"]))
    return out


def topic_sections(tid: str, books: dict) -> list:
    """Every book section linked to a topic: (book key, section dict, end pdf page)."""
    hits = []
    for key, b in books.items():
        secs = b["sections"]
        for i, s in enumerate(secs):
            if tid in s.get("topics", []):
                nxt = secs[i + 1]["pdfPage"] if i + 1 < len(secs) else s["pdfPage"] + 8
                hits.append((key, s, max(s["pdfPage"], nxt - 1)))
    return hits


def ced_lookup(tid: str) -> str:
    for f in CED.glob("*.json"):
        d = json.load(open(f))
        for code, info in d.get("alignment", {}).items():
            if tid in info.get("topics", []):
                return f"{d['course']} {code} {info['title']}"
    return ""


def clean(text: str) -> str:
    # collapse the layout spacing a little but keep line structure
    lines = [re.sub(r"[ \t]{3,}", "   ", ln.rstrip()) for ln in text.splitlines()]
    out, blank = [], 0
    for ln in lines:
        if not ln.strip():
            blank += 1
            if blank > 1:
                continue
        else:
            blank = 0
        out.append(ln)
    return "\n".join(out)


def cmd_topic(args):
    maps, books = load_maps(), load_books()
    topics = all_topics(maps)
    for tid in args.ids:
        if tid not in topics:
            print(f"!! {tid}: not on any map"); continue
        t, mid, ui, utitle = topics[tid]
        print(f"=== {tid}  {t['title']}")
        print(f"map: {mid} · unit {ui}: {utitle}" + (f" · course: {t['course']}" if t.get('course') else ""))
        print(f"scope: {t.get('summary','')}")
        print(f"prereqs: {', '.join(t.get('prereqs', [])) or '—'}")
        print(f"aliases: {', '.join(t.get('aliases', [])) or '—'}")
        ced = ced_lookup(tid)
        if ced:
            print(f"College Board: {ced}")
        secs = topic_sections(tid, books)
        if not secs:
            print("textbook sections: none linked (teach from scope; say so in the lesson's sources)")
        for key, s, end in secs:
            print(f"  book: {s['cite']}  “{s['title']}”  pdf pages {s['pdfPage']}–{end}"
                  + (f"  (printed p. {s['printedPage']})" if s.get('printedPage') else "")
                  + ("" if (BOOKTEXT / f"{key}.txt").exists() else "  [no text layer]"))
        print()


def find_section(b: dict, num: str):
    num_n = num.replace("§", "").strip()
    for s in b["sections"]:
        if s["num"] == num_n or s["cite"].endswith(num_n) or s["cite"] == num_n:
            return s
    for s in b["sections"]:
        if num_n.lower() in s["title"].lower():
            return s
    return None


def section_range(b: dict, s: dict):
    secs = b["sections"]
    i = secs.index(s)
    nxt = secs[i + 1]["pdfPage"] if i + 1 < len(secs) else s["pdfPage"] + 8
    return s["pdfPage"], max(s["pdfPage"], nxt - 1)


def cmd_section(args):
    books = load_books()
    if args.key not in books:
        sys.exit(f"unknown book key {args.key!r}; keys: {', '.join(books)}")
    b = books[args.key]
    s = find_section(b, args.num)
    if not s:
        sys.exit(f"no section {args.num!r} in {args.key}; try `booktool.py outline` or grep")
    lo, hi = section_range(b, s)
    hi = min(hi, lo + args.max - 1)
    pages = book_pages(args.key)
    print(f"=== {s['cite']}  “{s['title']}”  pdf pages {lo}–{hi}  topics: {', '.join(s.get('topics', []))}")
    for p in range(lo, hi + 1):
        if p - 1 < len(pages):
            print(f"\n----- pdf page {p} -----")
            print(clean(pages[p - 1]))


def cmd_pages(args):
    pages = book_pages(args.key)
    to = args.to or args.frm
    for p in range(args.frm, to + 1):
        if 1 <= p <= len(pages):
            print(f"\n----- {args.key} pdf page {p} -----")
            print(clean(pages[p - 1]))


def cmd_grep(args):
    pages = book_pages(args.key)
    pat = re.compile(re.escape(args.phrase).replace(r"\ ", r"\s+"), re.IGNORECASE)
    n = 0
    for i, pg in enumerate(pages, 1):
        flat = " ".join(pg.split())
        for m in pat.finditer(flat):
            a, z = max(0, m.start() - args.C), min(len(flat), m.end() + args.C)
            print(f"p.{i}: …{flat[a:z]}…")
            n += 1
            if n >= args.limit:
                print(f"(stopped at {args.limit} hits; use --limit)"); return
    if n == 0:
        print("no hits")


def cmd_outline(args):
    maps = load_maps()
    topics = all_topics(maps)
    m = maps.get(args.map) or sys.exit(f"unknown map {args.map!r}; maps: {', '.join(maps)}")
    print(f"# {m['name']} ({m['id']}) — {sum(len(u['topics']) for u in m['units'])} topics")
    for ui, u in enumerate(m["units"], 1):
        print(f"\n## Unit {ui}: {u['title']}" + (f"  — {u['note']}" if u.get('note') else ""))
        for t in u["topics"]:
            tid = t if isinstance(t, str) else t["id"]
            td = topics[tid][0]
            flag = f" [{td['course']}]" if td.get("course") else ""
            print(f"  {tid:9s} {td['title']}{flag}")


def cmd_ced(args):
    f = CED / f"{args.map}.json"
    if not f.exists():
        sys.exit(f"no College Board list for {args.map}; available: "
                 + ", ".join(sorted(p.stem for p in CED.glob('*.json'))))
    d = json.load(open(f))
    print(f"# {d['course']} — {d.get('source','')}")
    for u in d["units"]:
        print(f"\n## {u['unit']}: {u['title']}" + (f"  ({u['weight']})" if u.get('weight') else ""))
        for code, title in u["topics"]:
            al = d.get("alignment", {}).get(code, {}).get("topics", [])
            print(f"  {code:6s} {title}" + (f"   → {', '.join(al)}" if al else "   → (unmapped)"))


def cmd_books(args):
    books = load_books()
    for key, b in books.items():
        f = BOOKTEXT / f"{key}.txt"
        pages = len(book_pages(key)) if f.exists() else 0
        print(f"{key:13s} {b['title'][:55]:55s} sections={len(b['sections']):4d} "
              f"{'text pages=' + str(pages) if pages else 'NO TEXT LAYER'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("topic"); p.add_argument("ids", nargs="+"); p.set_defaults(fn=cmd_topic)
    p = sub.add_parser("section"); p.add_argument("key"); p.add_argument("num")
    p.add_argument("--max", type=int, default=3); p.set_defaults(fn=cmd_section)
    p = sub.add_parser("pages"); p.add_argument("key"); p.add_argument("frm", type=int)
    p.add_argument("to", type=int, nargs="?"); p.set_defaults(fn=cmd_pages)
    p = sub.add_parser("grep"); p.add_argument("key"); p.add_argument("phrase")
    p.add_argument("-C", type=int, default=120); p.add_argument("--limit", type=int, default=25)
    p.set_defaults(fn=cmd_grep)
    p = sub.add_parser("outline"); p.add_argument("map"); p.set_defaults(fn=cmd_outline)
    p = sub.add_parser("ced"); p.add_argument("map"); p.set_defaults(fn=cmd_ced)
    p = sub.add_parser("books"); p.set_defaults(fn=cmd_books)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
