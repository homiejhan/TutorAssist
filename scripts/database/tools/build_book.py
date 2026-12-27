#!/usr/bin/env python3
"""
build_book.py — assemble a subject's lessons into one textbook PDF.

    python3 scripts/database/tools/build_book.py algebra-1 [geometry …]   # one or more map ids
    python3 scripts/database/tools/build_book.py --all
    python3 scripts/database/tools/build_book.py --all --jobs 4 --out books/

Each lesson is compiled once into `_build/lessons/<ID>.pdf` (rebuilt only when its .txt
or the generator changes). The book is: a title page, a table of contents (unit and
lesson titles with page numbers, built from book.json), then every lesson in map order,
with PDF bookmarks per unit and per lesson. A borrowed lesson (SAT Math, Calculus BC)
is taken from its owner's folder, so every book is complete on its own.
Output: `books/<map id>.pdf` (override with --out).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import BUILD, DB, GEN  # noqa: E402
CACHE = BUILD / "lessons"
NAVY = colors.HexColor("#19468C")
MUTED = colors.HexColor("#6B7482")


def gen_hash() -> str:
    return hashlib.sha1(GEN.read_bytes()).hexdigest()[:12]


def compile_lesson(src: Path, out: Path, ghash: str) -> tuple:
    stamp = out.with_suffix(".stamp")
    key = hashlib.sha1(src.read_bytes()).hexdigest()[:12] + ghash
    if out.exists() and stamp.exists() and stamp.read_text() == key:
        return out, None
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, str(GEN), str(src), "-o", "lesson", "--outdir", td],
                           capture_output=True, text=True, errors="replace")
        if r.returncode != 0:
            return out, (r.stderr or r.stdout)[-600:]
        out.parent.mkdir(parents=True, exist_ok=True)
        Path(td, "lesson.pdf").replace(out)
    stamp.write_text(key)
    return out, None


def draw_front(path: Path, book: dict, toc: list, first_page: int, n_lessons: int, n_pages: int):
    """Title page + contents. toc: [(level, label, title, page)]"""
    c = canvas.Canvas(str(path), pagesize=letter)
    W, H = letter
    # title page
    c.setFillColor(NAVY)
    c.rect(0, H - 3.2 * inch, W, 3.2 * inch, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Times-Bold", 34)
    c.drawString(0.9 * inch, H - 1.7 * inch, book["name"])
    c.setFont("Times-Roman", 14)
    c.drawString(0.9 * inch, H - 2.2 * inch, "TutorAssist textbook · one lesson per map topic")
    c.setFillColor(colors.black)
    c.setFont("Times-Roman", 12)
    y = H - 4.0 * inch
    desc = book.get("description", "")
    for line in _wrap(desc, 95):
        c.drawString(0.9 * inch, y, line)
        y -= 16
    y -= 10
    stats = [f"{len(book['units'])} units · {n_lessons} lessons · {n_pages} pages",
             "Textbooks: " + (", ".join(book.get("books", [])) or "none uploaded (taught from the College Board CED)"),
             "Every lesson: Key ideas · Worked examples · Common mistakes · Practice · Answer Key",
             "Each lesson is named by its topic ID (e.g. A1.9.4), the same ID TutorAssist tracks in a",
             "student's covered list, so a student's progress is a checklist of this book's lessons."]
    for s in stats:
        c.drawString(0.9 * inch, y, s)
        y -= 16
    c.showPage()
    # contents
    page_no = 0

    def header():
        nonlocal y, page_no
        page_no += 1
        c.setFont("Times-Bold", 20)
        c.setFillColor(NAVY)
        c.drawString(0.8 * inch, H - 0.9 * inch, "Contents" + (" (continued)" if page_no > 1 else ""))
        c.setFillColor(colors.black)
        y = H - 1.3 * inch

    header()
    for level, label, title, page in toc:
        need = 26 if level == 0 else 14
        if y < 0.8 * inch + need:
            c.showPage()
            header()
        if level == 0:
            y -= 8
            c.setFont("Times-Bold", 12)
            c.setFillColor(NAVY)
            c.drawString(0.8 * inch, y, f"{label}  {title}"[:90])
            c.setFillColor(colors.black)
            c.drawRightString(W - 0.8 * inch, y, str(page))
            y -= 15
        else:
            c.setFont("Courier", 9)
            c.setFillColor(MUTED)
            c.drawString(1.0 * inch, y, label)
            c.setFillColor(colors.black)
            c.setFont("Times-Roman", 10.5)
            c.drawString(1.75 * inch, y, title[:80])
            c.drawRightString(W - 0.8 * inch, y, str(page))
            y -= 13
    c.showPage()
    c.save()


def _wrap(text, n):
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    if line:
        out.append(line)
    return out


def front_pages(n_entries: int) -> int:
    # 1 title page + contents pages (≈ 48 lesson rows per page, units take ~2 rows)
    return 1 + max(1, -(-int(n_entries * 1.12) // 46))


def build(mid: str, out_dir: Path, jobs: int) -> Path:
    book = json.load(open(DB / mid / "book.json"))
    entries = [(u, t) for u in book["units"] for t in u["topics"]]
    ghash = gen_hash()
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        res = list(ex.map(lambda ut: compile_lesson(DB / ut[1]["file"], CACHE / f"{ut[1]['id']}.pdf", ghash),
                          entries))
    errs = [(p, e) for p, e in res if e]
    if errs:
        for p, e in errs:
            print(f"!! {p.stem}: {e}", file=sys.stderr)
        raise SystemExit(f"{len(errs)} lesson(s) failed to compile")
    readers = [PdfReader(str(p)) for p, _ in res]
    n_front = front_pages(len(entries) + len(book["units"]))
    # page numbers (1-based physical pages in the final book)
    toc, page = [], n_front + 1
    starts = []
    for (u, t), r in zip(entries, readers):
        starts.append((u, t, page))
        page += len(r.pages)
    n_pages = page - 1
    last_unit = None
    for u, t, pg in starts:
        if u["n"] != last_unit:
            toc.append((0, f"Unit {u['n']}", u["title"], pg))
            last_unit = u["n"]
        toc.append((1, t["id"], t["title"], pg))
    with tempfile.TemporaryDirectory() as td:
        fp = Path(td, "front.pdf")
        draw_front(fp, book, toc, n_front + 1, len(entries), n_pages)
        front = PdfReader(str(fp))
        if len(front.pages) != n_front:   # contents ran longer/shorter than estimated: redo
            shift = len(front.pages) - n_front
            toc = [(lv, lb, ti, pg + shift) for lv, lb, ti, pg in toc]
            starts = [(u, t, pg + shift) for u, t, pg in starts]
            draw_front(fp, book, toc, n_front + 1 + shift, len(entries), n_pages + shift)
            front = PdfReader(str(fp))
        w = PdfWriter()
        for p in front.pages:
            w.add_page(p)
        w.add_outline_item("Contents", 1)
        unit_item, last_unit = None, None
        for (u, t, pg), r in zip(starts, readers):
            for p in r.pages:
                w.add_page(p)
            if u["n"] != last_unit:
                unit_item = w.add_outline_item(f"Unit {u['n']}: {u['title']}", pg - 1)
                last_unit = u["n"]
            w.add_outline_item(f"{t['id']}  {t['title']}", pg - 1, parent=unit_item)
        w.add_metadata({"/Title": f"{book['name']} — TutorAssist textbook",
                        "/Subject": f"{len(entries)} lessons by map topic ID"})
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"{mid}.pdf"
        with open(out, "wb") as fh:
            w.write(fh)
    total = len(PdfReader(str(out)).pages)
    print(f"{mid:12s} {len(entries):3d} lessons  {total:4d} pages  {out.stat().st_size / 1e6:5.1f} MB  -> {out}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("maps", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--out", default=str(BUILD / "books"))
    a = ap.parse_args()
    ids = [p.parent.name for p in sorted(DB.glob("*/book.json"))] if a.all else a.maps
    if not ids:
        sys.exit("give map ids or --all")
    for mid in ids:
        build(mid, Path(a.out), a.jobs)


if __name__ == "__main__":
    main()
