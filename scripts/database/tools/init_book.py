#!/usr/bin/env python3
"""
init_book.py — create (or refresh) a subject's book.json and unit folders from its map.

    python3 scripts/database/tools/init_book.py algebra-1 [physics-1 …]      # one or more map ids
    python3 scripts/database/tools/init_book.py --all

book.json is the table of contents TutorAssist and the build tools read:
  {id, name, description, map, books, units:[{n, title, note, folder, topics:[
      {id, title, summary, prereqs, aliases, course?, file, owner, status, ced:[…], sections:[…]}]}]}

A topic is defined by exactly one map (its *owner*); other maps that list it point at the
owner's file (`file` is then a path relative to database/, starting with the owner's folder).
`status` is "missing" until the lesson file exists, then "written"; verify.py sets
"verified" once a lesson passes every check. Existing lesson files are never touched.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _paths import DB, MAPS  # noqa: E402
CED = HERE / "ced"


def slug(text: str, maxlen: int = 48) -> str:
    t = text.replace("²", "2").replace("³", "3").replace("′", "").replace("ⁿ", "n")
    t = t.replace("ˣ", "x").replace("ₐ", "a").replace("½", "half").replace("π", "pi")
    t = t.replace("√", "sqrt").replace("∞", "inf").replace("°", "deg").replace("≠", "ne")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").lower()
    if len(t) > maxlen:
        t = t[:maxlen].rsplit("-", 1)[0]
    return t or "topic"


def load_maps():
    maps = {}
    for f in sorted((MAPS / "default").glob("*.json")):
        m = json.load(open(f))
        maps[m["id"]] = m
    return maps


def load_books():
    out = {}
    for f in sorted((MAPS / "books").glob("*.json")):
        b = json.load(open(f))
        out[b["key"]] = b
    return out


def ced_index():
    """topic id -> [ "AP Physics 1 2.5 Newton's Second Law", ... ]"""
    idx = {}
    for f in CED.glob("*.json"):
        d = json.load(open(f))
        for code, info in d.get("alignment", {}).items():
            for t in info["topics"]:
                idx.setdefault(t, []).append(f"{d['course']} {code} {info['title']}")
    return idx


def owners(maps):
    """topic id -> (map id, unit index, unit title, topic dict)"""
    own = {}
    for mid, m in maps.items():
        for ui, u in enumerate(m["units"], 1):
            for t in u["topics"]:
                if isinstance(t, dict):
                    own.setdefault(t["id"], (mid, ui, u["title"], t))
    return own


def unit_folder(ui: int, title: str) -> str:
    return f"{ui:02d}-{slug(title, 40)}"


def lesson_file(mid: str, ui: int, utitle: str, t: dict) -> str:
    return f"{mid}/{unit_folder(ui, utitle)}/{t['id']}_{slug(t['title'])}.txt"


def build(mid: str, maps, books, own, cedx) -> dict:
    m = maps[mid]
    units = []
    for ui, u in enumerate(m["units"], 1):
        topics = []
        for t in u["topics"]:
            tid = t if isinstance(t, str) else t["id"]
            omid, oui, outitle, td = own[tid]
            f = lesson_file(omid, oui, outitle, td)
            secs = []
            for key, b in books.items():
                for s in b["sections"]:
                    if tid in s.get("topics", []):
                        secs.append({"cite": s["cite"], "title": s["title"], "pdfPage": s["pdfPage"]})
            entry = {
                "id": tid, "title": td["title"], "summary": td.get("summary", ""),
                "prereqs": td.get("prereqs", []), "aliases": td.get("aliases", []),
            }
            if td.get("course"):
                entry["course"] = td["course"]
            entry.update({
                "file": f, "owner": omid,
                "status": "written" if (DB / f).exists() else "missing",
                "ced": cedx.get(tid, []), "sections": secs,
            })
            topics.append(entry)
        units.append({"n": ui, "title": u["title"], "note": u.get("note", ""),
                      "folder": f"{mid}/{unit_folder(ui, u['title'])}", "topics": topics})
    return {"id": mid, "name": m["name"], "description": m.get("description", ""),
            "map": f"maps/default/{mid}.json", "books": m.get("books", []),
            "cedFile": f"tools/ced/{mid}.json" if (CED / f"{mid}.json").exists() else None,
            "units": units}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("maps", nargs="*")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    maps, books, cedx = load_maps(), load_books(), ced_index()
    own = owners(maps)
    ids = list(maps) if args.all else args.maps
    if not ids:
        sys.exit("give map ids or --all")
    for mid in ids:
        book = build(mid, maps, books, own, cedx)
        (DB / mid).mkdir(parents=True, exist_ok=True)
        for u in book["units"]:
            if any(t["owner"] == mid for t in u["topics"]):
                (DB / u["folder"]).mkdir(parents=True, exist_ok=True)
        json.dump(book, open(DB / mid / "book.json", "w"), indent=1, ensure_ascii=False)
        n = sum(len(u["topics"]) for u in book["units"])
        o = sum(1 for u in book["units"] for t in u["topics"] if t["owner"] == mid)
        w = sum(1 for u in book["units"] for t in u["topics"] if t["status"] != "missing")
        print(f"{mid:12s} units={len(book['units']):2d} topics={n:3d} own={o:3d} written={w:3d}")


if __name__ == "__main__":
    main()
