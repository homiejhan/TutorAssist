#!/usr/bin/env python3
"""Run every lesson's verification script and report the ones that fail.

    python3 scripts/database/check_all.py [-j JOBS] [PATTERN]

Each ``verification/**/<ID>_check.py`` re-derives the numbers in one lesson (worked
examples and the Answer Key) with sympy/numpy and prints one line per check, ending in
True or False. A script fails when it exits non-zero or prints a check that is False.
Scripts run from the repo root, so a script can open its lesson as
``tutorassist/template/database/<map>/<unit>/<ID>_*.txt``.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FALSE = re.compile(r"(^|[\s:=(\[,])False\s*[)\],]?\s*$")


def run(script: Path) -> tuple[Path, bool, int, str]:
    try:
        p = subprocess.run([sys.executable, str(script)], cwd=REPO, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return script, False, 0, "timed out"
    out = p.stdout + p.stderr
    lines = out.splitlines()
    # A check line reports its verdict first ("True  …") or last ("… True"); a line that
    # starts with True passed even if it prints a False value further along.
    falses = [ln for ln in lines if (ln.lstrip().startswith("False") or FALSE.search(ln))
              and not ln.lstrip().startswith("True") and not re.search(r"\b0 False\b", ln)]
    trues = sum(ln.count("True") for ln in lines)
    ok = p.returncode == 0 and not falses
    why = "" if ok else ("\n".join(falses[:5]) or out.strip()[-600:])
    return script, ok, trues, why


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pattern", nargs="?", default="", help="only scripts whose name contains this (e.g. A1.9 or P1.)")
    ap.add_argument("-j", "--jobs", type=int, default=8)
    a = ap.parse_args()
    scripts = sorted(p for p in (HERE / "verification").rglob("*_check.py") if a.pattern in p.name)
    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(run, scripts))
    bad = [r for r in results if not r[1]]
    for s, _, _, why in bad:
        print(f"FAIL {s.relative_to(HERE)}\n    " + why.replace("\n", "\n    "))
    print(f"scripts: {len(results)}  passed: {len(results) - len(bad)}  failed: {len(bad)}  "
          f"checks true: {sum(r[2] for r in results)}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
