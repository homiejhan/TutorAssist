#!/usr/bin/env python3
"""
giveaways.py — find practice items that are already worked above the Answer Key, and
"Graph …" examples with no picture.

    python3 scripts/database/tools/giveaways.py [--book MAP] [--list]

For each lesson, every math span ($…$) of 7+ significant characters in a Practice part
(a)…(h) is looked for in Sections 1–3 (Key ideas, Worked examples, Common mistakes). A hit
means a student can read the answer's setup (or the answer) before solving the part.
Separately, a worked example whose statement says "Graph"/"Sketch"/"Draw" with no
[graph]/[figure]/[diagram]/[solid]/[graph3d] block inside that example is reported.
Output: one line per finding; a summary count at the end. Exit 0 always (it is a report).
"""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import DB, GEN  # noqa: E402

spec = importlib.util.spec_from_file_location("wg", GEN)
wg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wg)

MATH = re.compile(r"\$\$?([^$]+?)\$\$?")
PART = re.compile(r"^\s*\(([a-h])\)[.)]?\s+(.*)$")
PIC_OPEN = re.compile(r"^\s*\[(graph|figure|diagram|solid|graph3d)\b", re.I)
EX = re.compile(r"^\s*\*\*Example\s+([A-D])\b[^*]*\*\*(.*)$")
GRAPH_WORD = re.compile(r"\b(Graph|Sketch|Draw|Plot)\b")


def norm(s: str) -> str:
    s = s.replace("\\left", "").replace("\\right", "").replace("\\,", "").replace("\\!", "")
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    return re.sub(r"\s+", "", s)


def significant(s: str) -> bool:
    core = re.sub(r"[{}()\\]", "", s)
    return len(core) >= 7 and bool(re.search(r"\d", core)) and bool(re.search(r"[A-Za-z+\-*/^=]", core))


def scan(path: Path):
    data = wg.parse_worksheet(path.read_text(encoding="utf-8"))
    secs = {p["num"]: p["lines"] for p in data["problems"]}
    above = "\n".join("\n".join(secs.get(n, [])) for n in (1, 2, 3))
    above_n = norm(above)
    out = []
    # 1. practice spans repeated above
    part = None
    for ln in secs.get(4, []):
        m = PART.match(ln)
        if m:
            part = m.group(1)
            text = m.group(2)
        elif part and ln.strip() and not PIC_OPEN.match(ln):
            text = ln
        else:
            continue
        for mm in MATH.finditer(text):
            span = mm.group(1)
            if significant(span) and norm(span) in above_n:
                out.append(("given-away", f"({part}) ${span.strip()}$ also appears in Sections 1–3"))
                break
    # 2. "Graph ..." examples without a picture
    lines = secs.get(2, [])
    i = 0
    while i < len(lines):
        m = EX.match(lines[i])
        if m:
            j = i + 1
            while j < len(lines) and not EX.match(lines[j]):
                j += 1
            block = lines[i:j]
            stmt = m.group(2)
            if GRAPH_WORD.search(stmt) and not any(PIC_OPEN.match(b) for b in block):
                out.append(("no-picture", f"Example {m.group(1)} says '{GRAPH_WORD.search(stmt).group(1)}' but draws nothing"))
            i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book")
    ap.add_argument("--list", action="store_true", help="print only file paths with findings")
    a = ap.parse_args()
    files = sorted(DB.glob(f"{a.book or '*'}/[0-9][0-9]-*/*.txt"))
    counts = {"given-away": 0, "no-picture": 0}
    flagged = 0
    for f in files:
        res = scan(f)
        if not res:
            continue
        flagged += 1
        if a.list:
            print(f.relative_to(DB))
            continue
        print(f.relative_to(DB))
        for kind, msg in res:
            counts[kind] += 1
            print(f"   {kind}: {msg}")
    if not a.list:
        print(f"\n{len(files)} lessons scanned; {flagged} with findings; "
              f"{counts['given-away']} practice parts repeated above the key; "
              f"{counts['no-picture']} 'Graph' examples without a picture")


if __name__ == "__main__":
    main()
