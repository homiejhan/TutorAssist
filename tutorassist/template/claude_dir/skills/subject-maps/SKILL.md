---
name: subject-maps
description: The tutor's subject maps — every topic of Pre-Algebra, Algebra I, Geometry, Algebra II, Precalculus, Calculus AB/BC, SAT Math and AP Physics 1 in teaching order, each linked to the textbook sections that teach it, plus the tutor's own syllabus maps. Use it to pick what a student learns next, to turn a roster topic into its textbook pages, to mark topics covered after a session, and to build a new map from a class syllabus.
---

# Subject maps

`maps/` in the workspace holds the maps:

- `maps/default/*.json` — one map per subject, shipped and refreshed by the app. **Never edit.**
- `maps/books/*.json` — every section of the tutor's textbooks (printed number, printed title,
  PDF start page), each linked to the map topics it teaches. Shipped by the app. **Never edit.**
- `maps/custom/*.json` — the tutor's own maps (e.g. built from a class syllabus). Yours to
  write when the tutor asks for one (Workflow C in CLAUDE.md).

A **topic** is one lesson, with a permanent ID (`A1.9.4` = Algebra I, unit 9, topic 4), a
title, a one-line scope (`summary`: what the lesson teaches and where its boundary is), and
direct prerequisites. A topic is defined once and may be listed by several maps (the SAT map
and syllabus maps re-use subject topics), so a student's progress carries across maps.

A student's roster entry points at maps with two optional fields:
- `maps` — map ids, main map first. When absent, the maps are picked from `subject`.
- `covered` — the topic IDs already taught. A set, not a log. "Not covered yet" is never
  stored anywhere: it is simply every topic on the student's maps that isn't in `covered`.

## The script

Run from the workspace (any python3):

```
python3 .claude/skills/subject-maps/scripts/maplib.py <command> …
```

| Need | Command |
|---|---|
| All maps | `maplib.py list` |
| A map's units and topics in order | `maplib.py outline algebra-1` |
| A topic in full: scope, prerequisites, what it leads to, **textbook sections with PDF pages** | `maplib.py topic A1.9.4 [A1.9.5 …]` |
| A roster entry → topic ID (works for `A1.9.4: …` and for old cites like `Holt-A1 §7-4: …`) | `maplib.py resolve "ENTRY" ["ENTRY" …]` |
| Find a topic by words | `maplib.py search "difference of squares"` (`--map algebra-1` to limit) |
| A student's maps, progress per unit, and next uncovered topics | `maplib.py student "Name"` |
| The next uncovered topics, written as roster entries | `maplib.py next "Name" -n 4 --skip A1.9.4 A1.9.5` |
| Mark topics taught / undo | `maplib.py cover "Name" A1.9.4 A1.9.5` · `maplib.py uncover "Name" A1.9.5` |
| Set a student's maps (first = main) / back to the subject's map | `maplib.py use "Name" sat-math algebra-2` · `maplib.py use "Name"` |
| Put a new map first and keep the ones they follow now | `maplib.py use "Name" lincoln-alg2-2026 --keep` |
| A topic's lesson in `database/` (path, sources, standards) | `maplib.py lesson A1.9.4 [P1.2.7 …]` (a roster entry works too) |
| A student's maps as a textbook: every lesson, ✓ covered / · not yet | `maplib.py book "Name"` (`--todo` for what's left, `--subject` for one subject) |
| Check every map and link (run after writing a map) | `maplib.py lint` |

`cover`, `uncover` and `use` edit `roster.json` themselves (and bump `lastUpdated`); don't
also hand-edit those two fields in the same run.

**A student with several subjects** has a `subjects` list instead of `subject` / `maps` /
`coverNextSession`, one entry per subject (`subject`, optional `maps`, its own
`coverNextSession`, optional `days`). `student` shows each subject's maps, days and queue;
`next` and `use` need `--subject "AP Physics 1"` (the subject's name or one of its map ids):

```
python3 .claude/skills/subject-maps/scripts/maplib.py next "Riley" --subject "AP Physics 1" -n 3
python3 .claude/skills/subject-maps/scripts/maplib.py use "Riley" lincoln-physics --keep --subject "AP Physics 1"
```

`cover`/`uncover` need no subject: `covered` is one set for the student, and each map counts
the topics on it.

## Roster entries for topics

`coverNextSession` entries are written `ID: Title (Book cite)` — e.g.
`A1.9.4: Factoring ax² + bx + c (Holt-A1 §7-4)`. `next` prints them in exactly this form,
citing the student's `textbook` book when it has a section for the topic, otherwise the
first of the topic's map's preferred books (`"books"` in the map file) that does. Older entries in the textbook-cite form (`Holt-A1 §7-4: Factoring ax² +
bx + c`) still resolve; rewrite them in the new form when you next write that list.

## Where lesson content comes from

The map says *what* to teach and in what order; the topic's lesson in `database/` and the
textbook say *how*. Every default-map topic has a lesson named by its ID (`lesson ID` prints
its path and the printed textbook pages it was written from): read it first — its Key ideas,
worked examples, common mistakes and practice types are the starting point for the topic's
worksheet — then check it against the textbook section. For each
topic, `topic ID` lists the linked sections and their PDF start pages, the map's preferred
books first. Pick the section by: the student's `textbook` book first, then the `books.json`
→ `subjectDefaults` row for their subject if the tutor set one, otherwise the first section
`topic` lists. Read that section's pages with the textbook-interpreter
skill (`pages` from the listed PDF page) before writing — and teach at the **topic's** scope
(its `summary`), since one book section can span two topics.

A topic with **no** linked section in any uploaded book (e.g. pre-algebra arithmetic topics,
AP-only Precalculus topics, all of AP Physics 1 for now) is still taught: write from the
topic's `summary` and standard practice, apply the Verification Standard in full, and say in
**Needs your input** — one line per run, listing those topics — that no uploaded textbook
covers them yet (so the tutor can upload one). Its lesson in `database/` (written from the
course framework) is then the reference to teach from.

## Writing a map (syllabus maps — Workflow C)

A custom map file, `maps/custom/<id>.json` (id: short, lowercase, hyphens, e.g.
`lincoln-alg2-2026`):

```json
{
  "id": "lincoln-alg2-2026",
  "name": "Lincoln HS Algebra II (2026–27)",
  "kind": "syllabus",
  "subjects": [],
  "description": "Ms. Lee's Algebra II syllabus, unit by unit, matched to the Algebra II map.",
  "source": {"file": ".work/inbox/2026-10-31/syllabus.pdf", "course": "Algebra II", "school": "Lincoln HS",
             "textbook": "Big Ideas Algebra 2", "basedOn": ["algebra-2"]},
  "units": [
    {"title": "Unit 1: Linear Functions", "note": "Weeks 1–3",
     "topics": ["A2.1.2", "A2.1.3", "A1.6.1",
                {"id": "X.lincoln-alg2-2026.1.1", "title": "Writing Linear Models from Context",
                 "summary": "…", "prereqs": ["A1.5.7"], "aliases": []}]}
  ]
}
```

- Units follow the syllabus's own units/chapters/weeks, in its order, with its unit names,
  and topics follow the syllabus's line order (lint's prerequisite-order warnings for that
  are expected — report them).
- `source.basedOn` names the base map: the subject map for the course itself.
- Topics are **bare-string IDs of existing topics** wherever one matches (search and read
  `outline` of the matching default map — usually the course's subject map, but a syllabus
  can pull from several). Only for a syllabus item that no topic covers, define a new topic
  with id `X.<map id>.<unit>.<n>` and the same fields as default topics (title, one-line
  `summary`, direct `prereqs`, `aliases`).
- Each topic appears once. Keep prerequisites earlier than the topics that need them unless
  the syllabus deliberately orders it otherwise (lint warns; mention it in your report).
- **Exhaustiveness:** after the syllabus units, add a last unit titled
  `Also on the <Map Name> map` listing, in map order, every topic of the base map that the
  syllabus didn't include — so a student on this map still meets everything eventually. The
  tutor can delete that unit if they don't want it.
- `subjects` stays empty (a syllabus map is chosen per student, not by subject).
- Run `maplib.py lint` until it reports 0 errors.
