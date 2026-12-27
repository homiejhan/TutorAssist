# Writing a lesson for the TutorAssist database

One lesson = one map topic = one Worksheet Studio `.txt` file, named by its topic ID. The
lesson is a self-contained textbook section: it teaches the topic at its map scope, from
the linked textbook section(s), and ends with verified practice. Every lesson follows the
same skeleton so tools (and students) always know where things are.

The lessons live in `tutorassist/template/database/<map>/<NN-unit>/` (the app installs
them into every workspace as `database/`); the tools below are in `scripts/database/` and
run from the repo root. `BOOKTEXT` must point at the textbooks' extracted text (default
`~/TutorAssist/.work/other/booktext`, one `pdftotext` file per book) — it's never committed.

## Before you write a topic

1. `python3 scripts/database/tools/booktool.py topic ID` — the topic card: scope (`summary`), prerequisites,
   aliases, the College Board code it serves, and the textbook sections that teach it.
2. **Read the textbook pages first** — `python3 scripts/database/tools/booktool.py section KEY NUM`
   (e.g. `section Holt-A1 7-4`, `section Jacobs-Geo "Ch. 7 L. 6"`, `section Demana-Calc 5.2`).
   Read the *preferred* book for the subject first (the order in the map's `books` list),
   then skim one other if it treats the topic differently. The book supplies the
   definitions, the method, the vocabulary, the notation and the example style. If the
   textbook and your memory disagree, **the textbook wins** — rework the lesson. The text
   is OCR output; repair obvious OCR damage ("fundion" → "function") rather than copying it.
3. **Teach the topic's scope, not the section's.** One book section often spans two map
   topics (and the next topic is its own lesson); the map `summary` is the boundary.
4. If no uploaded book covers the topic (`textbook sections: none linked`), teach it from
   the scope, the College Board description and standard practice, and write
   `sources: none uploaded; CED x.y` in `[meta]` so the gap is visible.

## The skeleton (copy it exactly)

```
A1.9.4 — Factoring $ax^2 + bx + c$
Algebra I · Unit 9: Factoring Polynomials · Holt-A1 §7-4 · Jacobs-EA Ch. 10 L. 7
[settings density: normal, spacing: none, part-spacing: compact, nameline: off, keep: off]
[meta id: A1.9.4, map: algebra-1, unit: 9, title: Factoring ax² + bx + c, sources: Holt-A1 §7-4 (pp. 480–486); Jacobs-EA Ch. 10 L. 7, standards: SAT S6; TEKS A.10E, prereqs: A1.9.3; A1.9.2, next: A1.9.5, version: 1]

Section 1. **Key ideas**
[box: Vocabulary] … every new term in bold, defined before it is used … [/box]
[box: Key idea] … the idea in plain words, then the method as (1) (2) (3) steps … [/box]
[box gold: <the one rule students trip on>] … [/box]            ← optional, at most one or two
[box gray: Connections] Builds on …  Leads to … [/box]

Section 2. **Worked examples**
**Example A (<what it shows>).** …
- **Step label:** work
- **Check:** …
**Example B (<a different case>).** …
**Example C (<edge case / common trap / application>).** …

Section 3. **Common mistakes**
[box red: Watch out]
- **Mistake.** Why it is wrong and what to do instead.
[/box]

Section 4. **Practice**
<one line of instructions>
(a) … (b) … … (f)–(h)

Answer Key
4. (a) full worked solution … **Answer:** …
  (b) …
```

Rules the skeleton encodes:

- **Line 1** is the title `ID — Title` (math in `$…$`). **Line 2** is the subtitle:
  `Subject · Unit N: Unit title · <book cites>` (` · ` between items). **Line 3** is the
  settings line exactly as shown. **Line 4** is `[meta …]`: `id`, `map`, `unit`, `title`
  (plain text, no `$`), `sources` (book sections with printed pages when known, `;`
  separated; or `none uploaded; CED x.y`), `standards` (CED codes / SAT skill / TEKS
  as known, `;` separated, or `—`), `prereqs` (`;` separated IDs), `next` (the next topic
  on the map), `version: 1`. Commas separate keys, so never put a comma inside a value.
- **Four sections, in this order, with these exact titles**: Key ideas · Worked examples ·
  Common mistakes · Practice — written as `Section 1.` … `Section 4.` (the generator
  prints them as "Section N."; an older generator prints "Problem N." — harmless).
  Then `Answer Key` with one entry `4.` holding every practice part.
- **Vocabulary box first**, with every term the lesson uses **bold** and defined before it
  is used; terms the book names are named as the book names them (say so if a second
  book uses another word). Re-define a prerequisite's term in one clause if the lesson
  leans on it.
- **Key idea box**: explain the idea before naming it; a procedure is numbered `(1)`,
  `(2)` … one step per line; formulas in display math on their own `$$…$$` line.
  Theorems/postulates are stated exactly, in the book's wording, and labeled as the book
  labels them (Jacobs: "Theorem 23", Holt: "Theorem 7-4-1" …) when the book numbers them.
- **Connections box**: one line *Builds on* (prerequisite IDs with titles) and one line
  *Leads to* (the `next` topic and other later topics that use this one).
- **Worked examples**: two to four. A covers the main case; B a different case; C an
  edge case, a trap, or an application; D only when the scope has a fourth distinct case.
  Each step is a bullet with a bold label, longer math on an indented `$$…$$`
  continuation line, and every example ends with a **Check** (substitute back, multiply
  out, units, limiting case) — exactly as the textbook's examples check.
- **Common mistakes**: 3–5 bullets, each a *named* error with the fix. Draw them from the
  book's cautions ("Remember!", "Caution", "Helpful Hint", "Common Error") where it has any.
- **Practice**: 6–8 parts that span the scope in the order the examples taught it,
  easy → hard, the last one or two in context (a word problem, an application, a
  "which of these" conceptual item). New numbers — never copy a book exercise. No hints
  and no answers anywhere above `Answer Key`.
- **Answer Key**: a worked solution for every part, ending in **Answer:** when the work
  runs more than two lines. Continuation lines for parts (b)… are indented two spaces.

## Visuals

Use a figure whenever the textbook would: a graph for anything about a graph, a figure
for any geometry statement, a free-body diagram for any force problem, a table for data.
- `[graph] … [/graph]` — coordinate graphs (functions, inequalities, points, polygons,
  vectors, piecewise pieces). Always compute the window from the actual intercepts /
  vertex / intersections and say in the text what the picture shows.
- `[figure] … [/figure]` — to-scale geometry built from the problem's own numbers
  (triangles from SSS/SAS/ASA, quadrilaterals, circles, arcs, tick marks, angle arcs,
  right-angle marks, parallel arrows, altitudes, labels). `measure` / `lengths` /
  `angles` print computed values — use them in the answer key, never in the question.
- `[diagram] … [/diagram]` — physics and 3-D pictures (free-body diagrams, inclines,
  pulleys, springs, projectile paths, motion graphs with areas, solids, solids of
  revolution, cross-sections, 3-D axes with vectors). See SKILL.md "Diagrams".
- `[solid]` and `[graph3d]` in lessons use the skill's own notation (`cone radius 2 height 4`,
  `surface z = …`, `revolve y = … from 0 to 4 about x-axis`). The app has a second notation
  (`graphs_3d.md`) and sends each block to whichever can read it. A `[graph3d]` with only
  points and vectors fits both, so start it with `grid: off` to keep the lesson's view angles
  (`tests/test_studio.py` checks this).
- `| pipe | tables` — tables of values, data tables, the ac-method table.
A figure's labels must match its construction (a side labeled 5 is 5 long). Pictures in
the question must not give away the answer. Side-by-side blocks: separate them with a
single blank line.

## Verification (not optional)

Every number, factorization, solution, limit, derivative, integral, angle, probability and
unit conversion in the examples and the answer key is checked by an independent second
pass before the file is saved:

1. Write `scripts/database/verification/<ID>_check.py` (sympy for algebra/calculus; plain
   arithmetic with fractions for pre-algebra; numeric for physics with SI units) that
   recomputes every answer from the problem statement — not from your solution — and
   prints `True`/`False` per part. Fix the lesson until every line is `True`;
   `python3 scripts/database/check_all.py ID` runs it (no argument runs all of them).
2. Compile the lesson:
   `python3 tutorassist/studio/worksheet_gen.py <file> --outdir /tmp/lesson-out` must end in `-> …pdf`
   with no "Input error" and no LaTeX error. Fix the source, not the PDF.
3. `python3 scripts/database/tools/lint_lessons.py <file>` must report `OK` (structure, meta, IDs,
   sections, answer-key coverage, no bare `$`, no answers above the key).
4. Re-read the textbook section once more against your Key idea box: same definitions,
   same method, same notation, same sign conventions.

## Style

- Plain-language build-up: define every term before using it; explain the idea, then name
  it. Short sentences. One idea per line inside boxes.
- `\$` for a literal dollar sign; every `$…$` closes on its line; `**bold**` labels;
  `(1)` for steps (never `1.` — that starts a new section). Unicode like ² ° ≤ π ✓ − is fine
  in text or math; the generator translates it.
- Original problems only. Base difficulty and style on the book's exercises and on the
  course's exam (AP / SAT / TEKS) — never reproduce them.
- Length: 2–4 PDF pages. Do not pad; do not truncate the scope.
