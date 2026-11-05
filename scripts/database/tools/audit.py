#!/usr/bin/env python3
"""
audit.py — whole-database coverage and consistency report.

    python3 scripts/database/tools/audit.py            # print the report
    python3 scripts/database/tools/audit.py --fix-meta # rewrite each lesson's [meta] prereqs/next/map/unit
                                      # from the map (the map is canonical), then report

Checks
  1. every topic on every map has exactly one lesson file, named by its ID, in its owner's
     folder, and no lesson file is orphaned
  2. each lesson's [meta] id / map / unit / prereqs / next agree with the map
  3. every College Board topic (AP CED codes, SAT skills) aligns to topics whose lessons exist
  4. sources: how many lessons are grounded in an uploaded textbook vs taught from scope
Writes COVERAGE.md next to this folder.
"""
import argparse
import importlib.util
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import DB, GEN  # noqa: E402
spec = importlib.util.spec_from_file_location("wg", GEN)
wg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wg)

META_RE = re.compile(r"^\s*\[\s*meta\b\s*[:=]?\s*([^\]]*)\]\s*$", re.IGNORECASE | re.MULTILINE)


def books():
    out = {}
    for f in sorted(DB.glob("*/book.json")):
        b = json.load(open(f))
        out[b["id"]] = b
    return out


def next_on_owner(b):
    """id -> next topic id on the owner map (or '—')"""
    seq = [t["id"] for u in b["units"] for t in u["topics"]]
    return {tid: (seq[i + 1] if i + 1 < len(seq) else "—") for i, tid in enumerate(seq)}


def set_meta(text, updates):
    m = META_RE.search(text)
    inner = m.group(1)
    meta = wg._parse_meta(inner)
    meta.update(updates)
    order = ["id", "map", "unit", "title", "sources", "standards", "prereqs", "next", "version"]
    keys = order + [k for k in meta if k not in order]

    def fmt(v):
        return f'"{v}"' if "," in v else v
    new = "[meta " + ", ".join(f"{k}: {fmt(meta[k])}" for k in keys if k in meta) + "]"
    return text[:m.start()] + new + text[m.end():]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix-meta", action="store_true")
    args = ap.parse_args()
    bk = books()
    lines = []
    P = lines.append
    problems = 0

    # ---- 1. one lesson per topic
    owned = {}
    for mid, b in bk.items():
        nxt = next_on_owner(b)
        for u in b["units"]:
            for t in u["topics"]:
                if t["owner"] == mid:
                    owned[t["id"]] = (mid, u["n"], t, nxt[t["id"]])
    files = {p.name.split("_", 1)[0]: p for p in DB.glob("*/[0-9][0-9]-*/*.txt")}
    missing = [i for i in owned if i not in files]
    orphans = [i for i in files if i not in owned]
    misplaced = [i for i in owned if i in files and str(files[i].relative_to(DB)) != owned[i][2]["file"]]

    # ---- 2. meta agreement (fix if asked)
    meta_diffs = Counter()
    fixed = 0
    src_kind = Counter()
    by_book_src = defaultdict(Counter)
    for tid, (mid, un, t, nx) in owned.items():
        if tid not in files:
            continue
        p = files[tid]
        text = p.read_text(encoding="utf-8")
        meta = wg.parse_worksheet(text)["meta"]
        want = {"id": tid, "map": mid, "unit": str(un),
                "prereqs": "; ".join(t["prereqs"]) if t["prereqs"] else "—", "next": nx}
        diff = {}
        for k, v in want.items():
            have = (meta.get(k) or "").strip()
            norm = lambda s: re.sub(r"\s*;\s*", ";", s).strip().rstrip(".")
            if k == "prereqs":
                if set(filter(None, norm(have).replace("—", "").split(";"))) != set(t["prereqs"]):
                    diff[k] = v
            elif norm(have) != norm(v):
                diff[k] = v
        for k in diff:
            meta_diffs[k] += 1
        if diff and args.fix_meta:
            p.write_text(set_meta(text, diff), encoding="utf-8")
            fixed += 1
        s = (meta.get("sources") or "").lower()
        kind = "none uploaded" if s.startswith("none") else ("partial" if "none uploaded" in s else "textbook")
        src_kind[kind] += 1
        by_book_src[mid][kind] += 1

    # ---- 3. College Board coverage
    ced_rows = []
    for f in sorted((HERE / "ced").glob("*.json")):
        d = json.load(open(f))
        n_codes, n_ok = 0, 0
        gaps = []
        for u in d["units"]:
            for code, title in u["topics"]:
                n_codes += 1
                tops = d["alignment"][code]["topics"]
                have = [x for x in tops if x in files]
                if tops and len(have) == len(tops):
                    n_ok += 1
                else:
                    gaps.append(f"{code} {title} → missing {sorted(set(tops) - set(have)) or 'no topics'}")
        ced_rows.append((f.stem, d["course"], n_codes, n_ok, gaps))

    # ---- report
    total_topics = sum(sum(len(u["topics"]) for u in b["units"]) for b in bk.values())
    P("# Database coverage report\n")
    P("Generated by `scripts/database/tools/audit.py`. The maps in `maps/default/` are canonical; every lesson is named by "
      "its map topic ID, so a student's `covered` list in `roster.json` maps one-to-one onto lessons.\n")
    P("## Books\n")
    P("| Book (map id) | Units | Topics on the map | Lessons it owns | Lessons it borrows | Written |")
    P("|---|---:|---:|---:|---:|---:|")
    for mid, b in bk.items():
        n = sum(len(u["topics"]) for u in b["units"])
        own = sum(1 for u in b["units"] for t in u["topics"] if t["owner"] == mid)
        w = sum(1 for u in b["units"] for t in u["topics"] if t["id"] in files)
        P(f"| {b['name']} (`{mid}`) | {len(b['units'])} | {n} | {own} | {n - own} | {w}/{n} |")
    P(f"\n{len(owned)} unique topics, {len(files)} lesson files, {total_topics} map entries "
      "(SAT Math and Calculus BC re-use lessons owned by other books).\n")
    P("## Structural checks\n")
    P(f"- Topics with no lesson: **{len(missing)}** {missing[:20] if missing else ''}")
    P(f"- Lesson files not on any map: **{len(orphans)}** {orphans[:20] if orphans else ''}")
    P(f"- Lessons in the wrong folder: **{len(misplaced)}** {misplaced[:20] if misplaced else ''}")
    md = ", ".join(f"{k} {v}" for k, v in meta_diffs.items()) or "none"
    P(f"- `[meta]` fields that disagreed with the map{' (now fixed: ' + str(fixed) + ' files)' if args.fix_meta else ''}: {md}")
    problems += len(missing) + len(orphans) + len(misplaced)
    P("\n## College Board coverage\n")
    P("Each AP Course and Exam Description topic (and each digital-SAT skill) is aligned to the map "
      "topics that teach it (`scripts/database/tools/ced/*.json` in the TutorAssist repo). A code counts as covered when every aligned topic "
      "has a lesson.\n")
    P("| List | Course | Codes | Covered |")
    P("|---|---|---:|---:|")
    for stem, course, n, ok, gaps in ced_rows:
        P(f"| `{stem}` | {course} | {n} | {ok}/{n} |")
        problems += len(gaps)
    for stem, course, n, ok, gaps in ced_rows:
        for g in gaps:
            P(f"- {stem}: {g}")
    P("\n## Grounding in the uploaded textbooks\n")
    P("`[meta] sources` names the textbook sections a lesson was written from. *none uploaded* means no "
      "uploaded book teaches the topic (it was taught from the map scope and the College Board "
      "description); *partial* means a book covers part of the scope.\n")
    P("| Book | From a textbook | Partly | No uploaded book |")
    P("|---|---:|---:|---:|")
    for mid, c in by_book_src.items():
        P(f"| `{mid}` | {c['textbook']} | {c['partial']} | {c['none uploaded']} |")
    P(f"| **All** | {src_kind['textbook']} | {src_kind['partial']} | {src_kind['none uploaded']} |")
    (DB / "COVERAGE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
