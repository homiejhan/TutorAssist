#!/usr/bin/env python3
"""
lint_lessons.py — structural checks for database lessons (see AUTHORING.md).

    python3 scripts/database/tools/lint_lessons.py FILE [FILE …]        lint files
    python3 scripts/database/tools/lint_lessons.py --book algebra-1     lint every written lesson of a book,
                                                       list the missing ones
    python3 scripts/database/tools/lint_lessons.py --all                every book
    add --compile to also build each PDF (slower) and report its page count

Exit status 1 if any file fails. Prints one line per file: OK / FAIL with reasons.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import DB, GEN  # noqa: E402

spec = importlib.util.spec_from_file_location("wg", GEN)
wg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wg)

SECTION_TITLES = ["Key ideas", "Worked examples", "Common mistakes", "Practice"]
PART_RE = re.compile(r"^\s*\(([a-h])\)[.)]?\s+\S")
ANS_PART_RE = re.compile(r"\(([a-h])\)")
META_REQUIRED = ["id", "map", "unit", "title", "sources", "standards", "prereqs", "next", "version"]


def bare_dollar_lines(lines):
    bad = []
    for i, ln in enumerate(lines, 1):
        s = ln.replace("\\$", "")
        # count $ not part of $$ pairs: every $$ is two chars; a line must have an even count
        if s.count("$") % 2:
            bad.append(i)
    return bad


def lint_file(path: Path, compile_pdf: bool = False):
    errs, warns = [], []
    text = path.read_text(encoding="utf-8")
    raw_lines = text.splitlines()
    try:
        data = wg.parse_worksheet(text)
    except wg.WorksheetError as e:
        return [f"parse error: {e}"], warns, None

    # --- title / meta / filename agreement
    fname_id = path.name.split("_", 1)[0]
    title = data["title"]
    m = re.match(r"^\s*([A-Z]{1,3}\d?\.\d+\.\d+|SAT\.\d+\.\d+)\s+[—–-]\s+(.+)$", title)
    if not m:
        errs.append(f"line 1 must be 'ID — Title', got {title!r}")
    else:
        if m.group(1) != fname_id:
            errs.append(f"title ID {m.group(1)} ≠ filename ID {fname_id}")
    meta = data.get("meta", {})
    for k in META_REQUIRED:
        if k not in meta:
            errs.append(f"[meta] missing key '{k}'")
    if meta.get("id") and meta["id"] != fname_id:
        errs.append(f"[meta] id {meta['id']} ≠ filename ID {fname_id}")
    book_dir = path.parent.parent.name if path.parent.name != path.parent.parent.name else path.parent.name
    if meta.get("map") and meta["map"] != book_dir:
        errs.append(f"[meta] map {meta['map']} ≠ folder {book_dir}")
    if not data["subtitle"]:
        errs.append("line 2 (subtitle: Subject · Unit · book cites) is missing")
    st = data.get("settings", {})
    if st.get("nameline", True):
        errs.append("[settings] needs nameline: off")
    if st.get("keep", True):
        errs.append("[settings] needs keep: off")

    # --- sections
    probs = data["problems"]
    if len(probs) != 4:
        errs.append(f"expected 4 sections (Problem/Section 1–4), found {len(probs)}")
    sec_lines = {}
    for p in probs:
        first = p["lines"][0] if p["lines"] else ""
        tm = wg.TITLE_LINE_RE.match(first)
        want = SECTION_TITLES[p["num"] - 1] if 1 <= p["num"] <= 4 else None
        if not tm:
            errs.append(f"section {p['num']} has no bold title line")
        elif want and tm.group(1).strip().lower() != want.lower():
            errs.append(f"section {p['num']} title is {tm.group(1).strip()!r}, expected {want!r}")
        if p.get("word") != "Section":
            warns.append(f"section {p['num']} is written as 'Problem' — use 'Section {p['num']}.'")
        sec_lines[p["num"]] = p["lines"][1:] if tm else p["lines"]

    def has(n, pat):
        return any(re.search(pat, ln, re.IGNORECASE) for ln in sec_lines.get(n, []))

    if 1 in sec_lines:
        if not has(1, r"^\s*\[box[^\]]*vocab"):
            errs.append("Section 1 needs a [box: Vocabulary]")
        if not has(1, r"^\s*\[box[^\]]*key idea"):
            errs.append("Section 1 needs a [box: Key idea]")
        if not has(1, r"^\s*\[box[^\]]*connections"):
            errs.append("Section 1 needs a [box gray: Connections]")
    if 2 in sec_lines:
        n_ex = sum(1 for ln in sec_lines[2] if re.match(r"^\s*\*\*Example [A-D]", ln))
        if n_ex < 2:
            errs.append(f"Section 2 needs at least 2 '**Example A/B…**' paragraphs (found {n_ex})")
        if not has(2, r"\*\*Check"):
            errs.append("Section 2 examples need a **Check:** step")
    if 3 in sec_lines:
        if not has(3, r"^\s*\[box red"):
            errs.append("Section 3 needs a [box red: Watch out]")
        n_b = sum(1 for ln in sec_lines[3] if re.match(r"^\s*[-•]\s+", ln))
        if n_b < 3:
            errs.append(f"Section 3 needs at least 3 bullets (found {n_b})")
    parts = []
    if 4 in sec_lines:
        parts = [PART_RE.match(ln).group(1) for ln in sec_lines[4] if PART_RE.match(ln)]
        if len(parts) < 6:
            errs.append(f"Section 4 needs at least 6 parts (a)…(f) (found {len(parts)})")
        if parts != sorted(parts) or parts != [chr(ord('a') + i) for i in range(len(parts))]:
            errs.append(f"Section 4 parts must run (a), (b), … in order (found {parts})")
        if has(4, r"\*\*Answer") or has(4, r"^\s*Answer"):
            errs.append("Section 4 must not contain answers")

    # --- answer key
    ans = data["answers"]
    a4 = [a for a in ans if a["num"] == 4]
    if not a4:
        errs.append("Answer Key needs an entry '4.' with every practice part")
    else:
        body = "\n".join(a4[0]["lines"])
        found = set(ANS_PART_RE.findall(body))
        missing = [p for p in parts if p not in found]
        if missing:
            errs.append(f"Answer Key 4. is missing parts {missing}")
    extra = [a["num"] for a in ans if a["num"] != 4]
    if extra:
        warns.append(f"Answer Key has entries other than 4.: {extra}")

    # --- math hygiene
    bd = bare_dollar_lines(raw_lines)
    if bd:
        errs.append(f"odd number of $ on line(s) {bd[:6]} (escape literal dollars as \\$)")
    for i, ln in enumerate(raw_lines, 1):
        if re.search(r"(?<!\\)\$\$[^$]*$", ln) and ln.count("$$") == 1:
            errs.append(f"line {i}: $$ not closed on the same line")
            break

    pages = None
    if compile_pdf and not errs:
        with tempfile.TemporaryDirectory() as td:
            r = subprocess.run([sys.executable, str(GEN), str(path), "-o", "lesson", "--outdir", td],
                               capture_output=True, text=True)
            if r.returncode != 0:
                tail = (r.stderr or r.stdout).strip().splitlines()[-8:]
                errs.append("compile failed: " + " | ".join(tail))
            else:
                pi = subprocess.run(["pdfinfo", os.path.join(td, "lesson.pdf")], capture_output=True, text=True)
                pm = re.search(r"Pages:\s+(\d+)", pi.stdout)
                pages = int(pm.group(1)) if pm else None
                if pages and pages > 6:
                    warns.append(f"{pages} pages — long for one lesson (aim for 2–4)")
                if pages and pages < 2:
                    warns.append(f"{pages} page — thin for one lesson")
    return errs, warns, pages


def book_files(mid: str):
    b = json.load(open(DB / mid / "book.json"))
    for u in b["units"]:
        for t in u["topics"]:
            if t["owner"] == mid:
                yield t["id"], DB / t["file"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--book")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="only print failures and the summary")
    args = ap.parse_args()

    targets, missing = [], []
    if args.all or args.book:
        mids = [p.name for p in DB.iterdir() if (p / "book.json").exists()] if args.all else [args.book]
        for mid in sorted(mids):
            for tid, f in book_files(mid):
                (targets if f.exists() else missing).append((tid, f))
    for f in args.files:
        targets.append((Path(f).name.split("_", 1)[0], Path(f)))

    fails = 0
    for tid, f in targets:
        errs, warns, pages = lint_file(f, args.compile)
        rel = f.relative_to(DB) if str(f).startswith(str(DB)) else f
        if errs:
            fails += 1
            print(f"FAIL {rel}")
            for e in errs:
                print(f"     - {e}")
        elif not args.quiet:
            print(f"OK   {rel}" + (f"  ({pages} pp)" if pages else ""))
        for w in warns:
            print(f"     ! {w}")
    if missing:
        print(f"\n{len(missing)} lesson(s) not written yet:")
        for tid, f in missing[:400]:
            print(f"  {tid:9s} {f.relative_to(DB)}")
    print(f"\n{len(targets) - fails} passed, {fails} failed, {len(missing)} missing")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
