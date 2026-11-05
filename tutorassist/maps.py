#!/usr/bin/env python3
"""Subject maps: every topic a course teaches, in teaching order, with textbook links.

Standard library only. The app imports this module, and the same file is copied into
the workspace as ``.claude/skills/subject-maps/scripts/maplib.py`` so the agent can run
it with any python3.

Workspace layout::

    maps/default/*.json   maps that ship with the app (refreshed on every update)
    maps/books/*.json     textbook section lists, each section linked to map topics
    maps/custom/*.json    the tutor's own maps (e.g. built from a class syllabus)
    database/<map id>/    optional lesson database: one Worksheet Studio lesson per topic,
                          named by its ID (``database/algebra-1/09-…/A1.9.4_….txt``), with
                          ``book.json`` as the table of contents

A map file::

    {"id": "algebra-1", "name": "Algebra I", "kind": "default",
     "subjects": ["Algebra I", "Algebra 1"],          # roster subjects that pick this map
     "description": "...",
     "books": ["Holt-A1", "Jacobs-EA"],               # preferred textbooks for this map's topics, in order
     "units": [{"title": "Linear Equations", "note": "",
                "topics": [{"id": "A1.2.1", "title": "...", "summary": "...",
                            "prereqs": ["A1.1.4"], "aliases": [], "course": "AB"},
                           "GE.1.2"]}]}               # a bare string re-uses a topic defined elsewhere

Topic IDs are permanent: a student's ``covered`` list stores them. A topic is defined
once (in one map) and any number of maps may list it, so progress carries across maps.

Roster fields this module reads: ``maps`` (map ids, first = main map; empty → picked
from ``subject``) and ``covered`` (topic ids already taught). "Not covered yet" is never
stored: it is the map minus ``covered``.

A student with several subjects has ``subjects`` instead of ``subject`` / ``maps`` /
``coverNextSession``: one entry per subject, each with its own ``maps`` and
``coverNextSession`` plus the weekdays (``days``) it's taught on — no days on any
subject means they're taught together. ``covered`` stays one set for the student, so a
topic two maps share counts on both; each map still shows its own progress.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:\.[a-z0-9-]+)?(?:\.\d+)+$")  # A1.2.5, CA.6.11, X.ahs-alg1.3.2
LEADING_ID_RE = re.compile(r"^\s*([A-Z][A-Z0-9]*(?:\.[a-z0-9-]+)?(?:\.\d+)+)\b")
CITE_RE = re.compile(r"^\s*([A-Za-z][\w-]*)\s+(.+?)\s*(?::\s*(.*))?$")


# --------------------------------------------------------------------------- model
@dataclass
class Topic:
    id: str
    title: str
    summary: str = ""
    prereqs: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    course: str = ""
    home: str = ""  # map that defines it

    def public(self) -> dict:
        d = {"id": self.id, "title": self.title, "summary": self.summary, "prereqs": self.prereqs,
             "aliases": self.aliases, "home": self.home}
        if self.course:
            d["course"] = self.course
        return d


@dataclass
class Map:
    id: str
    name: str
    kind: str
    subjects: list[str]
    description: str
    units: list[dict]  # [{"title", "note", "topics": [ids]}]
    books: list[str] = field(default_factory=list)  # preferred book keys for the topics it defines
    path: str = ""
    source: dict = field(default_factory=dict)

    def topic_ids(self) -> list[str]:
        return [t for u in self.units for t in u["topics"]]


@dataclass
class Catalog:
    maps: dict[str, Map] = field(default_factory=dict)
    topics: dict[str, Topic] = field(default_factory=dict)
    books: dict[str, dict] = field(default_factory=dict)  # key -> book file (sections with "topics")
    problems: list[str] = field(default_factory=list)      # load-time errors
    ws: Path | None = None                                 # the workspace it was loaded from

    # topic id -> [(book key, section dict)], the topic's preferred books first
    def sections_for(self, tid: str, prefer: list[str] | None = None) -> list[tuple[str, dict]]:
        out = []
        for key, b in self.books.items():
            for s in b.get("sections", []):
                if tid in s.get("topics", []):
                    out.append((key, s))
        t = self.topics.get(tid)
        home = self.maps.get(t.home) if t else None
        order = [*(prefer or []), *(home.books if home else [])]
        rank = {k: i for i, k in reversed(list(enumerate(order)))}
        # stable: preferred books first, then the rest; inside a book, sections whose main topic is this one first
        out.sort(key=lambda x: (rank.get(x[0], len(order)), 0 if x[1].get("topics", [None])[0] == tid else 1))
        return out

    def maps_with(self, tid: str) -> list[str]:
        return [m.id for m in self.maps.values() if tid in m.topic_ids()]

    def leads_to(self, tid: str) -> list[str]:
        return [t.id for t in self.topics.values() if tid in t.prereqs]


# --------------------------------------------------------------------------- loading
def maps_dir(ws: Path) -> Path:
    return Path(ws) / "maps"


def _read(p: Path, problems: list[str]) -> dict | None:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        problems.append(f"{p.name}: not valid JSON ({e})")
        return None


def load(ws: Path) -> Catalog:
    root = maps_dir(ws)
    cat = Catalog()
    cat.ws = Path(ws)
    files = sorted((root / "default").glob("*.json")) + sorted((root / "custom").glob("*.json"))
    raw_maps = []
    for p in files:
        d = _read(p, cat.problems)
        if d is None:
            continue
        mid = str(d.get("id") or p.stem)
        if mid in cat.maps:
            cat.problems.append(f"{p.name}: map id {mid!r} is already used by {cat.maps[mid].path}")
            continue
        units = []
        for u in d.get("units", []):
            ids = []
            for t in u.get("topics", []):
                if isinstance(t, str):
                    ids.append(t)
                elif isinstance(t, dict) and t.get("id"):
                    tid = t["id"]
                    if tid in cat.topics:
                        cat.problems.append(f"{mid}: topic {tid} is defined twice (also in {cat.topics[tid].home})")
                    else:
                        cat.topics[tid] = Topic(
                            id=tid, title=str(t.get("title", "")).strip(), summary=str(t.get("summary", "")).strip(),
                            prereqs=[str(x) for x in t.get("prereqs", [])], aliases=[str(x) for x in t.get("aliases", [])],
                            course=str(t.get("course", "")), home=mid)
                    ids.append(tid)
                else:
                    cat.problems.append(f"{mid}: a topic in unit {u.get('title')!r} has no id")
            units.append({"title": str(u.get("title", "")), "note": str(u.get("note", "")), "topics": ids})
        m = Map(id=mid, name=str(d.get("name", mid)), kind=str(d.get("kind", "custom")),
                subjects=[str(s) for s in d.get("subjects", [])], description=str(d.get("description", "")),
                units=units, books=[str(b) for b in d.get("books", [])], path=str(p.relative_to(root)),
                source=d.get("source") or {})
        cat.maps[mid] = m
        raw_maps.append(m)
    for p in sorted((root / "books").glob("*.json")):
        d = _read(p, cat.problems)
        if d is not None and d.get("key"):
            cat.books[d["key"]] = d
    return cat


# --------------------------------------------------------------------------- lint
def lint(cat: Catalog) -> tuple[list[str], list[str]]:
    """(errors, warnings). Errors break the app or the agent; warnings are worth a look."""
    errors = list(cat.problems)
    warnings: list[str] = []
    for tid, t in cat.topics.items():
        if not ID_RE.match(tid):
            errors.append(f"{tid}: topic id should look like A1.2.5")
        if not t.title:
            errors.append(f"{tid}: no title")
        for p in t.prereqs:
            if p.startswith("@"):
                warnings.append(f"{tid}: unresolved prerequisite placeholder {p!r}")
            elif p not in cat.topics:
                errors.append(f"{tid}: prerequisite {p} doesn't exist")
            elif p == tid:
                errors.append(f"{tid}: lists itself as a prerequisite")
    for m in cat.maps.values():
        seen: dict[str, int] = {}
        order = m.topic_ids()
        for i, tid in enumerate(order):
            if tid not in cat.topics:
                errors.append(f"{m.id}: lists {tid}, which no map defines")
            if tid in seen:
                errors.append(f"{m.id}: lists {tid} twice")
            seen.setdefault(tid, i)
        for tid in order:
            t = cat.topics.get(tid)
            if not t:
                continue
            for p in t.prereqs:
                if p in seen and seen[p] > seen[tid]:
                    warnings.append(f"{m.id}: {tid} comes before its prerequisite {p}")
        if not m.units or not order:
            errors.append(f"{m.id}: has no topics")
    # cycles
    state: dict[str, int] = {}

    def visit(n: str, stack: list[str]) -> None:
        state[n] = 1
        for p in cat.topics[n].prereqs:
            if p not in cat.topics:
                continue
            if state.get(p) == 1:
                errors.append("prerequisite cycle: " + " → ".join(stack[stack.index(p):] + [n, p]) if p in stack
                              else f"prerequisite cycle through {n} and {p}")
            elif not state.get(p):
                visit(p, stack + [n])
        state[n] = 2

    for n in cat.topics:
        if not state.get(n):
            visit(n, [])
    for key, b in cat.books.items():
        cites = set()
        for s in b.get("sections", []):
            if s.get("cite") in cites:
                errors.append(f"books/{key}: duplicate cite {s.get('cite')}")
            cites.add(s.get("cite"))
            for tid in s.get("topics", []):
                if tid not in cat.topics:
                    errors.append(f"books/{key}: {s.get('cite')} links to {tid}, which doesn't exist")
    return errors, warnings


# --------------------------------------------------------------------------- text helpers
_STOP = {"a", "an", "the", "and", "of", "to", "in", "on", "with", "for", "by", "using", "its", "their", "is", "as"}


def _norm(s: str) -> str:
    s = s.lower().replace("²", "^2").replace("³", "^3").replace("–", "-").replace("—", "-")
    s = re.sub(r"[‘’'`]", "", s)
    return re.sub(r"[^a-z0-9^§.\- ]+", " ", s)


def _words(s: str) -> list[str]:
    out = []
    for w in _norm(s).replace("-", " ").split():
        w = w.strip(".")
        if not w or w in _STOP:
            continue
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def _cite_key(s: str) -> str:
    """'Holt-A1 §1-5' and 'holt-a1 §1-5: Solving…' → 'holt-a1 §1-5'; 'Jacobs-Geo Ch. 3 L. 6' kept whole."""
    s = s.split(":")[0]
    return re.sub(r"\s+", " ", s.strip().lower().replace("lesson", "l.").replace("chapter", "ch."))


def search(cat: Catalog, query: str, limit: int = 8, map_id: str | None = None) -> list[tuple[float, str]]:
    q = _words(query)
    if not q:
        return []
    pool = cat.maps[map_id].topic_ids() if map_id and map_id in cat.maps else list(cat.topics)
    scored = []
    qs = set(q)
    for tid in pool:
        t = cat.topics.get(tid)
        if not t:
            continue
        title = set(_words(t.title))
        alias = set(w for a in t.aliases for w in _words(a))
        body = set(_words(t.summary))
        score = 3 * len(qs & title) + 2 * len(qs & alias) + 1 * len(qs & body)
        if _norm(query).strip() == _norm(t.title).strip():
            score += 10
        if score:
            scored.append((score / (len(qs) + 0.5 * len(title)), tid))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored[:limit]


def resolve(cat: Catalog, text: str) -> list[str]:
    """A roster entry → topic ids.

    Accepts the map form ("A1.2.5: Title (Holt-A1 §2-3)"), a bare id, or a legacy
    textbook cite ("Holt-A1 §1-5: Solving Equations…", "Jacobs-Geo Ch. 3 L. 6: …").
    Returns [] when nothing matches confidently.
    """
    text = text.strip()
    m = LEADING_ID_RE.match(text)
    if m and m.group(1) in cat.topics:
        return [m.group(1)]
    key = _cite_key(text)
    for b in cat.books.values():
        for s in b.get("sections", []):
            if _cite_key(s.get("cite", "")) == key and s.get("topics"):
                return list(s["topics"])
    # chapter-only cite, e.g. "Jacobs-Geo Ch. 15: Geometric Solids" → that chapter's topics
    cm = re.match(r"^([\w-]+)\s+ch\.\s*(\w+)$", key)
    if cm:
        for b in cat.books.values():
            if b.get("key", "").lower() == cm.group(1):
                ids: list[str] = []
                for s in b.get("sections", []):
                    if str(s.get("chapter", "")).lower() == cm.group(2).lower():
                        ids += [t for t in s.get("topics", []) if t not in ids]
                if ids:
                    return ids
    title = text.split(":", 1)[1] if ":" in text else text
    hits = search(cat, re.sub(r"\(.*?\)", "", title), limit=2)
    if hits and hits[0][0] >= 1.2 and (len(hits) == 1 or hits[0][0] > hits[1][0] * 1.25):
        return [hits[0][1]]
    return []


# --------------------------------------------------------------------------- students
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def subject_entries(student: dict) -> list[dict]:
    """The student's subjects, one dict each: subject, days, maps, coverNextSession.

    A one-subject student keeps them in the top-level fields (``subject``, ``maps``,
    ``coverNextSession``); a student with several has a ``subjects`` list instead.
    """
    subs = [e for e in student.get("subjects") or [] if isinstance(e, dict) and str(e.get("subject", "")).strip()]
    if subs:
        return [{"subject": str(e["subject"]).strip(),
                 "days": [d for d in WEEKDAYS if d in (e.get("days") or [])],
                 "maps": [str(m) for m in e.get("maps") or []],
                 "coverNextSession": [str(x) for x in e.get("coverNextSession") or []]} for e in subs]
    return [{"subject": str(student.get("subject", "")).strip(), "days": [],
             "maps": [str(m) for m in student.get("maps") or []],
             "coverNextSession": [str(x) for x in student.get("coverNextSession") or []]}]


def subject_label(student: dict) -> str:
    return ", ".join(e["subject"] for e in subject_entries(student) if e["subject"])


def find_subject(cat: Catalog, student: dict, key: str) -> dict:
    """The student's subject entry named by `key` (its subject, or a map id it follows)."""
    k = _norm(key).strip()
    ents = subject_entries(student)
    for e in ents:
        if _norm(e["subject"]).strip() == k:
            return e
    for e in ents:
        if key in maps_for_subject(cat, e):
            return e
    names = ", ".join(e["subject"] for e in ents)
    raise KeyError(f"{student.get('name', '?')} has no subject {key!r} (their subjects: {names})")


def maps_for_subject(cat: Catalog, entry: dict) -> list[str]:
    """One subject's maps: its `maps` if set, else the default maps its subject names."""
    chosen = [m for m in entry.get("maps", []) or [] if m in cat.maps]
    if chosen:
        return chosen
    subject = entry.get("subject", "") or ""
    cands = sorted(((len(_norm(s).strip()), m.id, _norm(s).strip()) for m in cat.maps.values()
                    if m.kind == "default" for s in m.subjects), reverse=True)  # longest first: "calculus bc" beats "calculus"
    whole = _norm(subject).strip()
    for _, mid, ns in cands:  # the whole subject is a listed name ("Algebra 2/Trig")
        if ns == whole:
            return [mid]
    found: list[str] = []
    for part in re.split(r"[/,+&]| and ", subject):  # "SAT Math / Algebra II"
        part = _norm(part).strip()
        for _, mid, ns in cands:
            if ns and (part == ns or re.search(rf"(?<![\w-]){re.escape(ns)}(?![\w-])", part)):
                if mid not in found:
                    found.append(mid)
                break
    return found


def maps_for_student(cat: Catalog, student: dict) -> list[str]:
    """All of the student's maps, subject by subject (each subject's main map first)."""
    out: list[str] = []
    for e in subject_entries(student):
        out += [m for m in maps_for_subject(cat, e) if m not in out]
    return out


def subject_names(cat: Catalog) -> list[str]:
    """The subjects a student can be given: each default map's own name for its course, in course order."""
    out = []
    for m in summary(cat):
        if m["kind"] == "default" and m["subjects"] and m["subjects"][0] not in out:
            out.append(m["subjects"][0])
    return out


_GENERIC = {"ap", "honors", "math", "mathematics", "pre", "i", "ii", "iii", "1", "2", "3", "ab", "bc", "course",
            "advanced", "intro", "introduction", "high", "school", "grade", "th"}


def _title_words(cat: Catalog, entry: dict) -> list[str]:
    """Phrases that, in a calendar title, mean this subject: its name, its maps' subject names,
    and the name's distinctive word ("physics" in "AP Physics 1")."""
    phrases = [entry["subject"]]
    for mid in maps_for_subject(cat, entry):
        phrases += cat.maps[mid].subjects
    words = [w for w in _norm(entry["subject"]).replace("-", " ").split() if w not in _GENERIC and not w.isdigit()]
    phrases += words[:1]
    out = []
    for p in phrases:
        p = _norm(p).strip()
        if p and p not in out:
            out.append(p)
    return out


def session_subjects(cat: Catalog, student: dict, title: str = "", weekday: int | None = None,
                     chosen: list[str] | None = None) -> tuple[list[str], str]:
    """Which of a student's subjects one session teaches, and why.

    In order: subjects picked for the session by hand (`chosen`, from a session added in
    the app) → the calendar title naming some of them ("Riley – Physics") → the weekdays
    set on the subjects → all of them (taught together). Returns (subjects, how) with how
    in only / chosen / title / day / no-day / together; "no-day" means the subjects have
    weekdays but none is this session's day, so all are taught and prep should say so.
    """
    ents = subject_entries(student)
    names = [e["subject"] for e in ents if e["subject"]]
    if len(names) < 2:
        return names, "only"
    if chosen:
        want = {_norm(c).strip() for c in chosen}
        pick = [n for n in names if _norm(n).strip() in want]
        if pick:
            return pick, "chosen"
    rest = _norm(title)
    nm = _norm(student.get("name", "")).strip()
    if nm:
        rest = re.sub(rf"(?<![\w-]){re.escape(nm)}(?![\w-])", " ", rest)
    hits = [e["subject"] for e in ents
            if any(re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", rest) for p in _title_words(cat, e))]
    if hits and len(hits) < len(names):
        return hits, "title"
    if any(e["days"] for e in ents):
        if weekday is not None:
            day = WEEKDAYS[weekday]
            on = [e["subject"] for e in ents if day in e["days"]]
            if on:
                return on, "day"
        return names, "no-day"
    return names, "together"


def _queued(cat: Catalog, entries: list[dict]) -> set[str]:
    queued: set[str] = set()
    for ent in entries:
        for e in ent["coverNextSession"]:
            queued.update(resolve(cat, e))
    return queued


def progress(cat: Catalog, student: dict, map_id: str | None = None) -> list[dict]:
    covered = set(student.get("covered", []) or [])
    queued = _queued(cat, subject_entries(student))
    out = []
    for mid in ([map_id] if map_id else maps_for_student(cat, student)):
        m = cat.maps.get(mid)
        if not m:
            continue
        units = []
        lessons = lesson_index(cat.ws) if cat.ws is not None else {}
        for u in m.units:
            ts = [{"id": t, "title": cat.topics[t].title if t in cat.topics else t,
                   "covered": t in covered, "queued": t in queued, "lesson": t in lessons} for t in u["topics"]]
            units.append({"title": u["title"], "note": u["note"], "topics": ts,
                          "done": sum(x["covered"] for x in ts), "total": len(ts)})
        total = sum(u["total"] for u in units)
        done = sum(u["done"] for u in units)
        out.append({"id": m.id, "name": m.name, "kind": m.kind, "done": done, "total": total, "units": units})
    return out


def progress_by_subject(cat: Catalog, student: dict, n_next: int = 5) -> list[dict]:
    """Per subject: its weekdays, its maps' progress, and its next uncovered topics."""
    out = []
    for e in subject_entries(student):
        chosen = [m for m in e["maps"] if m in cat.maps]
        maps_ = [p for mid in maps_for_subject(cat, e) for p in progress(cat, student, mid)]
        out.append({"subject": e["subject"], "days": e["days"], "auto": not chosen, "maps": maps_,
                    "coverNextSession": e["coverNextSession"],
                    "next": next_topics(cat, student, n_next, subject=e["subject"]) if e["subject"] or chosen else []})
    return out


def next_topics(cat: Catalog, student: dict, n: int = 5, skip: set[str] | None = None,
                subject: str | None = None) -> list[str]:
    """The first topics of the student's maps (main map first) not covered yet, in map order.

    With `subject`, only that subject's maps (for a student with several subjects).
    """
    covered = set(student.get("covered", []) or []) | (skip or set())
    out: list[str] = []
    mids = maps_for_subject(cat, find_subject(cat, student, subject)) if subject else maps_for_student(cat, student)
    for mid in mids:
        for tid in cat.maps[mid].topic_ids():
            if tid not in covered and tid not in out and tid in cat.topics:
                out.append(tid)
                if len(out) >= n:
                    return out
    return out


def up_to(cat: Catalog, map_id: str, tid: str) -> list[str]:
    """Every topic in the map up to and including tid (for 'covered up to here')."""
    ids = cat.maps[map_id].topic_ids()
    return ids[: ids.index(tid) + 1] if tid in ids else []


def entry_for(cat: Catalog, tid: str, book_key: str | None = None) -> str:
    """The roster form of a topic: 'A1.2.5: Title (Holt-A1 §2-3)'.

    Cites the student's own book (book_key) when it teaches the topic, else the topic's
    map's preferred book that does, else any linked book.
    """
    t = cat.topics[tid]
    secs = cat.sections_for(tid, [book_key] if book_key else None)
    cite = f" ({secs[0][1]['cite']})" if secs else ""
    return f"{tid}: {t.title}{cite}"


# --------------------------------------------------------------------------- lesson database
_LESSON_INDEX: dict[tuple[str, int, int], dict[str, Path]] = {}
_LESSON_RE = re.compile(r"^([A-Z]{1,3}\d?\.\d+\.\d+|SAT\.\d+\.\d+)_")


def lesson_index(ws: Path) -> dict[str, Path]:
    """topic id -> lesson file in ``database/`` (empty when the workspace has no database).

    Cached per workspace until ``database/`` is replaced (an app update installs a new one)."""
    root = Path(ws) / "database"
    try:
        st = root.stat()
        stamp = (st.st_ino, st.st_mtime_ns)
    except OSError:
        stamp = (0, 0)
    key = (str(Path(ws).resolve()), *stamp)
    if key not in _LESSON_INDEX:
        idx: dict[str, Path] = {}
        if root.is_dir():
            for f in sorted(root.glob("*/[0-9][0-9]-*/*.txt")):
                m = _LESSON_RE.match(f.name)
                if m:
                    idx.setdefault(m.group(1), f)
        _LESSON_INDEX[key] = idx
    return _LESSON_INDEX[key]


def lesson_meta(path: Path) -> dict:
    """The ``[meta …]`` line of a lesson as a dict (commas split keys; quoted values may hold commas)."""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:8]:
        m = re.match(r"^\s*\[\s*meta\b\s*[:=]?\s*(.*)\]\s*$", line, re.I)
        if not m:
            continue
        out, buf, quote = {}, "", False
        for ch in m.group(1) + ",":
            if ch == '"':
                quote = not quote
            elif ch == "," and not quote:
                if ":" in buf:
                    k, v = buf.split(":", 1)
                    out[k.strip().lower().replace(" ", "_")] = v.strip()
                buf = ""
            else:
                buf += ch
        return out
    return {}


def lesson_for(ws: Path, tid: str) -> str | None:
    """Workspace-relative path of a topic's lesson, or None."""
    f = lesson_index(ws).get(tid)
    return str(f.relative_to(ws)) if f else None


def topic_info(cat: Catalog, tid: str) -> dict:
    t = cat.topics[tid]
    d = t.public()
    d["maps"] = cat.maps_with(tid)
    d["leadsTo"] = cat.leads_to(tid)
    d["sections"] = [{"book": k, "cite": s["cite"], "title": s.get("title", ""), "pdfPage": s.get("pdfPage")}
                     for k, s in cat.sections_for(tid)]
    if cat.ws is not None:
        d["lesson"] = lesson_for(cat.ws, tid)
    return d


COURSE_ORDER = ["pre-algebra", "algebra-1", "geometry", "algebra-2", "precalculus", "calculus-ab", "calculus-bc",
                "sat-math", "physics-1"]


def summary(cat: Catalog) -> list[dict]:
    """Every map, in course order (unknown and custom maps after, by name)."""
    rank = lambda m: (COURSE_ORDER.index(m.id) if m.id in COURSE_ORDER else len(COURSE_ORDER), m.name.lower())  # noqa: E731
    return [{"id": m.id, "name": m.name, "kind": m.kind, "description": m.description, "subjects": m.subjects,
             "units": len(m.units), "topics": len(m.topic_ids()), "path": m.path, "source": m.source}
            for m in sorted(cat.maps.values(), key=rank)]


def map_view(cat: Catalog, map_id: str) -> dict:
    m = cat.maps[map_id]
    units = []
    for u in m.units:
        ts = []
        for tid in u["topics"]:
            t = cat.topics.get(tid)
            if not t:
                continue
            d = t.public()
            d["sections"] = [{"book": k, "cite": s["cite"], "title": s.get("title", ""), "pdfPage": s.get("pdfPage")}
                             for k, s in cat.sections_for(tid)]
            d["lesson"] = lesson_for(cat.ws, tid) if cat.ws is not None else None
            ts.append(d)
        units.append({"title": u["title"], "note": u["note"], "topics": ts})
    return {"id": m.id, "name": m.name, "kind": m.kind, "description": m.description, "subjects": m.subjects,
            "source": m.source, "path": m.path, "units": units}


# --------------------------------------------------------------------------- roster edits (CLI)
def _roster(ws: Path) -> dict:
    return json.loads((Path(ws) / "roster.json").read_text(encoding="utf-8"))


def _student(data: dict, name: str) -> dict:
    hits = [s for s in data.get("students", []) if s.get("name", "").strip().lower() == name.strip().lower()]
    if len(hits) != 1:
        raise SystemExit(f"no single student named {name!r} in roster.json")
    return hits[0]


def _save_roster(ws: Path, data: dict) -> None:
    import datetime as _dt
    import os
    data["lastUpdated"] = _dt.date.today().isoformat()
    p = Path(ws) / "roster.json"
    tmp = p.with_name(f".{p.name}.tmp-{os.getpid()}")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


# --------------------------------------------------------------------------- CLI
def _find_ws(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "maps").is_dir() and (p / "roster.json").exists():
            return p
    return start


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="maplib.py", description="Subject maps: topics in teaching order.")
    ap.add_argument("--ws", default=None, help="workspace folder (default: found from the current folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="all maps")
    p = sub.add_parser("outline", help="a map's units and topics");  p.add_argument("map")
    p = sub.add_parser("topic", help="one or more topics in full"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("resolve", help="roster entry → topic id(s)"); p.add_argument("text", nargs="+")
    p = sub.add_parser("search", help="find topics by words"); p.add_argument("query"); p.add_argument("--map")
    p = sub.add_parser("student", help="a student's maps, progress and next topics"); p.add_argument("name")
    p = sub.add_parser("next", help="next uncovered topics for a student"); p.add_argument("name")
    p.add_argument("-n", type=int, default=5); p.add_argument("--book", help="book key to cite (default: student's textbook)")
    p.add_argument("--skip", nargs="*", default=[], help="topic ids to leave out (e.g. ones already queued)")
    p.add_argument("--subject", help="only this subject's maps (a student with several subjects)")
    p = sub.add_parser("cover", help="mark topics covered for a student"); p.add_argument("name"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("uncover", help="unmark topics"); p.add_argument("name"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("use", help="set a student's maps (first = main); no ids = back to their subject's map")
    p.add_argument("name"); p.add_argument("ids", nargs="*")
    p.add_argument("--keep", action="store_true", help="keep the maps they follow now (incl. ones from their subject) after these")
    p.add_argument("--subject", help="which subject's maps (required for a student with several subjects)")
    p = sub.add_parser("lesson", help="a topic's lesson in database/ (path, title, sources)"); p.add_argument("ids", nargs="+")
    p = sub.add_parser("book", help="a student's maps as a textbook: every lesson, ✓ covered or · not yet")
    p.add_argument("name"); p.add_argument("--subject", help="only this subject's maps")
    p.add_argument("--todo", action="store_true", help="only topics not covered yet")
    sub.add_parser("lint", help="check every map and book link")
    a = ap.parse_args(argv)
    ws = Path(a.ws).expanduser() if a.ws else _find_ws(Path.cwd())
    cat = load(ws)

    if a.cmd == "list":
        for s in summary(cat):
            print(f"{s['id']:<22} {s['kind']:<8} {s['topics']:>3} topics  {s['name']}  (subjects: {', '.join(s['subjects']) or '—'})")
    elif a.cmd == "outline":
        if a.map not in cat.maps:
            raise SystemExit(f"no map {a.map!r}; try: {', '.join(cat.maps)}")
        m = cat.maps[a.map]
        print(f"# {m.name} ({m.id})")
        for i, u in enumerate(m.units, 1):
            print(f"\n## {i}. {u['title']}" + (f" — {u['note']}" if u["note"] else ""))
            for tid in u["topics"]:
                t = cat.topics.get(tid)
                print(f"  {tid:<14} {t.title if t else '??'}" + (f" [{t.course}]" if t and t.course else ""))
    elif a.cmd == "topic":
        for tid in a.ids:
            if tid not in cat.topics:
                print(f"{tid}: no such topic"); continue
            d = topic_info(cat, tid)
            print(f"{tid}: {d['title']}" + (f"  [{d['course']}]" if d.get("course") else ""))
            if d["summary"]:
                print(f"  teaches: {d['summary']}")
            print(f"  maps: {', '.join(d['maps'])}")
            print(f"  prereqs: {', '.join(f'{p} {cat.topics[p].title}' if p in cat.topics else p for p in d['prereqs']) or '—'}")
            print(f"  leads to: {', '.join(d['leadsTo']) or '—'}")
            for s in d["sections"]:
                print(f"  book: {s['cite']}: {s['title']} (PDF p. {s['pdfPage']})")
            les = lesson_for(ws, tid)
            if les:
                print(f"  lesson: {les}")
            print()
    elif a.cmd == "resolve":
        for text in a.text:
            ids = resolve(cat, text)
            print(f"{text}\n  → " + (", ".join(f"{i} {cat.topics[i].title}" for i in ids) if ids else "NO MATCH — search by topic words"))
    elif a.cmd == "search":
        for score, tid in search(cat, a.query, map_id=a.map):
            print(f"{score:5.2f}  {tid:<14} {cat.topics[tid].title}  ({cat.topics[tid].home})")
    elif a.cmd in ("student", "next"):
        s = _student(_roster(ws), a.name)
        mids = maps_for_student(cat, s)
        if not mids:
            raise SystemExit(f"{s['name']}: no map — set `maps` in roster.json or use a subject a map lists")
        ents = subject_entries(s)
        if a.cmd == "student":
            for sub_ in progress_by_subject(cat, s):
                if len(ents) > 1:
                    when = "on " + ", ".join(sub_["days"]) if sub_["days"] else "no set days"
                    print(f"=== {sub_['subject']} ({when})")
                for p in sub_["maps"]:
                    print(f"{p['name']} ({p['id']}): {p['done']}/{p['total']} covered")
                    for u in p["units"]:
                        marks = "".join("•" if t["queued"] else ("✓" if t["covered"] else "·") for t in u["topics"])
                        print(f"  {u['done']:>2}/{u['total']:<2} {marks:<14} {u['title']}")
                print("Next uncovered: " + (", ".join(sub_["next"]) or "—"))
                if len(ents) > 1:
                    print("Cover Next Session: " + ("; ".join(sub_["coverNextSession"]) or "(empty)") + "\n")
            if len(ents) > 1:
                print("Several subjects: each has its own Cover Next Session in `subjects`; "
                      "use --subject with next/use. Teach " +
                      ("by weekday (schedule.json gives each session's subjects)." if any(e["days"] for e in ents)
                       else "them together in each session."))
            print("\n(✓ covered, • in a Cover Next Session (covered or not), · not yet)")
        else:
            if len(ents) > 1 and not a.subject:
                raise SystemExit(f"{s['name']} has several subjects ({subject_label(s)}): add --subject \"…\"")
            book = a.book
            if not book and s.get("textbook"):
                book = s["textbook"].split()[0]
            try:
                ids = next_topics(cat, s, a.n, set(a.skip), subject=a.subject)
            except KeyError as e:
                raise SystemExit(str(e.args[0])) from None
            for tid in ids:
                print(entry_for(cat, tid, book))
    elif a.cmd in ("cover", "uncover"):
        data = _roster(ws)
        s = _student(data, a.name)
        bad = [i for i in a.ids if i not in cat.topics]
        if bad:
            raise SystemExit(f"unknown topic id(s): {', '.join(bad)}")
        cov = list(s.get("covered", []) or [])
        if a.cmd == "cover":
            cov += [i for i in a.ids if i not in cov]
        else:
            cov = [i for i in cov if i not in a.ids]
        if cov:
            s["covered"] = cov
        else:
            s.pop("covered", None)
        _save_roster(ws, data)
        print(f"{s['name']}: {len(cov)} topics covered")
    elif a.cmd == "use":
        data = _roster(ws)
        s = _student(data, a.name)
        bad = [i for i in a.ids if i not in cat.maps]
        if bad:
            raise SystemExit(f"unknown map(s): {', '.join(bad)}; try: {', '.join(cat.maps)}")
        if s.get("subjects"):
            if not a.subject:
                raise SystemExit(f"{s['name']} has several subjects ({subject_label(s)}): add --subject \"…\"")
            try:
                want = find_subject(cat, s, a.subject)["subject"]
            except KeyError as e:
                raise SystemExit(str(e.args[0])) from None
            target = next(e for e in s["subjects"] if str(e.get("subject", "")).strip() == want)
            label = f"{s['name']} ({want})"
        else:
            target, label = s, s["name"]
        if a.ids:
            keep = maps_for_subject(cat, {"subject": target.get("subject", ""), "maps": target.get("maps", [])}) if a.keep else []
            target["maps"] = list(dict.fromkeys([*a.ids, *keep]))
        else:
            target.pop("maps", None)
        _save_roster(ws, data)
        print(f"{label}: maps = {', '.join(maps_for_subject(cat, target)) or 'none'}")
    elif a.cmd == "lesson":
        idx = lesson_index(ws)
        if not idx:
            raise SystemExit("no lesson database in this workspace (expected database/<map>/<unit>/<ID>_*.txt)")
        for tid in a.ids:
            ids = [tid] if tid in cat.topics else resolve(cat, tid)
            if not ids:
                print(f"{tid}: no such topic"); continue
            for i in ids:
                f = idx.get(i)
                if not f:
                    print(f"{i}: {cat.topics[i].title} — no lesson in database/ yet"); continue
                m = lesson_meta(f)
                print(f"{i}: {cat.topics[i].title}")
                print(f"  lesson: {f.relative_to(ws)}")
                if m.get("sources"):
                    print(f"  sources: {m['sources']}")
                if m.get("standards") and m["standards"] != "—":
                    print(f"  standards: {m['standards']}")
    elif a.cmd == "book":
        s = _student(_roster(ws), a.name)
        idx = lesson_index(ws)
        covered = set(s.get("covered", []) or [])
        if a.subject:
            try:
                mids = maps_for_subject(cat, find_subject(cat, s, a.subject))
            except KeyError as e:
                raise SystemExit(str(e.args[0])) from None
        else:
            mids = maps_for_student(cat, s)
        if not mids:
            raise SystemExit(f"{s['name']}: no map — set `maps` in roster.json or use a subject a map lists")
        for mid in mids:
            m = cat.maps[mid]
            ids = m.topic_ids()
            done = sum(1 for t in ids if t in covered)
            print(f"# {m.name} ({mid}): {done}/{len(ids)} lessons covered")
            for i, u in enumerate(m.units, 1):
                rows = [t for t in u["topics"] if not (a.todo and t in covered)]
                if not rows:
                    continue
                print(f"\n## {i}. {u['title']}")
                for tid in rows:
                    f = idx.get(tid)
                    mark = "✓" if tid in covered else "·"
                    print(f"  {mark} {tid:<10} {cat.topics[tid].title:<52} {f.relative_to(ws) if f else '(no lesson)'}")
            print()
        print("(✓ covered, · not yet — the same topic IDs as `covered` in roster.json)")
    elif a.cmd == "lint":
        errors, warnings = lint(cat)
        for w in warnings:
            print("warning:", w)
        for e in errors:
            print("ERROR:", e)
        n = sum(len(b.get("sections", [])) for b in cat.books.values())
        linked = sum(1 for b in cat.books.values() for s in b.get("sections", []) if s.get("topics"))
        print(f"{len(cat.maps)} maps, {len(cat.topics)} topics, {len(cat.books)} books ({linked}/{n} sections linked); "
              f"{len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
