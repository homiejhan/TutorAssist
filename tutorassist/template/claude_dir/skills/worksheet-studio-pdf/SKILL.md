---
name: "worksheet-studio-pdf"
description: Use whenever the user asks for a tutoring worksheet, problem set, diagnostic exam, quiz, or answer key as a finished PDF — including ones that need coordinate-plane graphs (lines, parabolas, inequalities, piecewise functions, blank grids, points/shapes, vectors), to-scale geometry figures (triangles from SSS/SAS/ASA, parallelograms, trapezoids, regular polygons, circles, arcs, sectors, lines, rays, vectors — with side/angle labels, congruence tick marks, angle arcs, right-angle marks, parallel arrows, dashed lines), tables (tables of values, fill-in tables, data tables), compact layouts for drill problems (4x4 grids, 2-4 columns), guided lessons (key-idea boxes, numbered steps, adjustable spacing), calculus graphs (shaded areas, Riemann sums, slope fields with solutions, tangent/secant lines, parametric, polar and implicit curves), number lines, physics diagrams (free-body diagrams, inclines with force components, pulleys and Atwood machines, springs, pendulums, projectile paths, circular motion, torque beams, fluid tanks and pipes), 3-D geometry solids (prisms, pyramids, cylinders, cones, spheres, frustums with hidden edges, labels, cross sections and nets), or 3-D graphs (surfaces, planes, 3-D vectors, lines and curves, solids of revolution with discs/washers, known cross sections). Generates plain-text content in Worksheet Studio's format and compiles it directly to a typeset PDF via worksheet_gen.py + pdflatex, skipping the manual copy-paste into https://homiejhan.github.io/pdfgenerator/. Also use if the user just wants the plain-text output for pasting into the website themselves.
---

> **Running inside TutorAssist.** This copy of the skill lives in
> `.claude/skills/worksheet-studio-pdf/` inside the tutor's workspace, and the workspace is
> your working directory. Wherever the instructions below mention `/home/claude`,
> `/mnt/user-data/...`, `/mnt/skills/...` or a `present_files` step, use the
> workspace instead: write `.txt` sources to `.work/sources/YYYY-MM-DD/` exactly as
> `CLAUDE.md` says (the app turns them into the session PDFs in `material/`), put scratch
> work in `.work/scratch/`, run scripts as `python3 .claude/skills/<skill>/<script>`, and
> skip any copy-to-outputs or present step — the app links every file listed in your
> final report.
> **The PDF generator is built into the app.** You only write the `.txt`; saving it builds the PDFs and gets you a build report (see *Workflow* below). There is no script to run here.

# Worksheet Studio — LaTeX backend skill

Source of truth for the text format: https://github.com/homiejhan/pdfgenerator
(README "Input format specification"). `worksheet_gen.py` in this skill is a
line-for-line port of that repo's `js/app.js` Model parser, re-targeted at a
real LaTeX toolchain (`pdflatex`) instead of the site's
KaTeX/html2canvas/jsPDF pipeline. Anything that parses correctly on the
website parses identically here — and since KaTeX's supported math subset is
itself a subset of real LaTeX, `$...$` / `$$...$$` spans pass through to
`pdflatex` almost verbatim, so output is vector text (searchable/selectable),
not a rasterized image like the website's export.

> **One intentional divergence from the website parser.** `**bold**` and
> `*italic*` spans that *wrap inline math* (e.g. `**Step 1: solve $x$.**`)
> now render correctly. The website applies markdown to each text fragment
> *after* splitting math out, so a `**…**` pair straddling a `$…$` span never
> matches and the literal asterisks leak into the output. `inline_format`
> here swaps math for placeholder tokens first, applies markdown to the whole
> line, then restores the math — so emphasis around math works. This is the
> only place output can differ from the site, and it differs in the direction
> you want (bold that would break on the website works here).

> **LaTeX-only extensions: graphs, figures, diagrams, solids, 3-D graphs, tables,
> compact layouts, formatting and spacing.** `[graph] ... [/graph]`, `[figure] ...
> [/figure]`, `[diagram] ... [/diagram]`, `[solid] ... [/solid]` and `[graph3d] ...
> [/graph3d]` blocks, `| pipe |` tables, `[grid N]` / `[columns N]` layouts, and the
> formatting/spacing syntax (`(1)` steps, `-` bullets, `[box]`, `>` callouts,
> `##` headings, `[space]`, `[lines N]`, `[newpage]`, `[settings]`, ...; see
> the sections below) render only through this script. The website does not know them and would
> show the raw lines as text, so a worksheet that uses them can't be
> round-tripped through the site.

## Workflow (inside TutorAssist)

TutorAssist has this skill's PDF generator built in, so the only thing you produce is
plain text:

1. Write the worksheet in the format below, with the Write tool, to
   `.work/sources/YYYY-MM-DD/{Student}_{Type}.txt`, where Type is `Guided`, `Eval` or
   `Homework` (CLAUDE.md says which documents a session gets).
2. The moment the file is saved, the app builds it into `material/YYYY-MM-DD/` and
   answers with a build report: the PDFs it made, the page count, which problem sits on
   which page, and anything wrong (a format error names the bad line; a LaTeX error
   quotes the text it choked on). Fix the `.txt` with Edit and it rebuilds. Never run a
   compiler, never render pages to images and never open the PDFs: the build report is
   your view of the pages.
3. An Eval or Homework source holds the questions *and* their `Answer Key` section. The
   app makes two PDFs from it: the student copy with no key, and `{Type}_Answers` with
   only the key. A Guided worksheet keeps its key at the end of the same PDF.
4. Always verify every answer computationally before writing the Answer Key.
   For graphs, also check that what's drawn matches what's asked: compute
   intercepts/intersections/vertices, and pick an `x:`/`y:` window that
   actually shows them.
   For figures, check that every label you *write* matches the drawn
   geometry (a side labeled 5 should be 5 long in the construction) — build
   shapes from the same measurements the problem states, or use `measure`
   to have the figure print the computed value.
5. Only when a source has `[figure]` blocks, the build report also lists preview images
   of the pages. Read those to check that labels are legible and nothing collides.

## Format spec (exhaustive — matches the parser exactly)

- **Line 1 must be the title** — even if it looks like a problem marker, the
  first non-blank line is *always* consumed as the title. **Line 2** (if
  present before any problem marker) becomes the subtitle. Never start a
  worksheet directly with `Problem 1.` — put a title line first, or problem 1
  silently becomes the title and numbering starts at 2.
- **Problem markers**, start of line, case-insensitive: `Problem 1.` `Problem 1)`
  `Problem 1:` `Question 1.` `Q1.` `#1.` `1.` `1)` `1:`. Pick ONE style per
  worksheet and use it consistently. Numbers sequential from 1.
- **Star/challenge**: leading `*` or `★` before the marker, e.g. `*Problem 5.`
  Renders as a gold star next to the problem number.
- **Sub-parts**: `(a)`, `(b)` ... `(h)`, parens required, `.` or `)` + space
  after the letter. Only for genuine sub-questions of the preceding problem.
- **Multiple choice**: plain paragraphs separated by blank lines — NOT a
  special syntax. Never put all four options on one line.
- **Answer Key**: a line reading `Answer Key`, `Answers`, or `Solutions`
  (optional trailing `:`) switches into answer mode; same numbering rules
  apply. Numbers must match problems above but don't need to be in order
  (they're sorted). Optional section — omit entirely if no key.
- **Math**: `$...$` inline, `$$...$$` displayed on its own line (renders as
  a centered `\[...\]` block when it's the only content on that line).
  KaTeX's LaTeX subset passes through to real LaTeX almost verbatim:
  `\frac{a}{b}`, `\sqrt{x}`, `x^2`, `x_1`, `\pi \theta`, `\le \ge \ne`,
  `\times \cdot`, `\in`, `\{ \}`, etc.
- **Currency**: `\$` ALWAYS for a literal dollar sign, NEVER a bare `$`
  outside math — this is the #1 source of broken output (a bare `$` desyncs
  math-span pairing for the rest of the line). Conveniently `\$` is also
  *already* the correct native LaTeX escape, so no translation happens —
  what parses on the website compiles here unchanged.
- **Light formatting**: `**bold**`, `*italic*` (single asterisk, don't
  nest). A bold/italic span **may enclose inline math** — e.g.
  `**Step 2: Compute $b^2$.**` renders the whole label bold with the math
  intact. Plain-text special characters (`& % # _ { } ~ ^`) outside math
  spans are auto-escaped for LaTeX — write them normally (e.g. `50%`,
  `x_1` as prose, `Smith & Sons`) and don't hand-escape them yourself.
- Every `$...$` / `$$...$$` span must close on the SAME line. A line that
  is only `$$...$$` is centered on its own line even when it sits inside a
  paragraph.
- `"straight quotes"` around a word or phrase become curly quotes; an inch
  mark (`5"`) is left alone.

## Formatting: titles, steps, bullets, boxes, line breaks

Use these to give lessons and worked examples real structure instead of
walls of text. All are LaTeX-only (the website shows the raw lines).

- **Problem title** — if a problem's first line is *only* bold text
  (`Problem 1. **§4.1 Common Factors**`), it becomes a larger navy title on
  the header line ("Problem 1. §4.1 Common Factors") with a thin rule under
  it, and the header is kept off the bottom of a page.
- **Numbered steps** — lines starting `(1)`, `(2)`, ... become a step list
  with navy number badges (hanging indent, one step per line). Lines
  starting `Step 1.` / `Step 1:` become a list labeled **Step 1.** in navy.
  (Never use `1.` / `1)` for steps — those start a new problem.)
- **Bullets** — lines starting `- ` (or `• `) become a bullet list. Good for
  the lines of a worked example: `- **Group:** $(x^3+4x^2)+(3x+12)$`.
- **Continuation lines** — a line indented 2+ spaces (or a tab) directly
  under a step, bullet, or (a) sub-part continues that item *on a new line*;
  a `$$...$$` continuation line is centered under the item. Works in the
  answer key too (`1. (a) ...` then an indented `$$...$$` line).
- **Callout boxes** — `[box]` ... `[/box]` on their own lines; anything can
  go inside (paragraphs, steps, bullets, math, tables, graphs).
  `[box: Key idea]` adds a bold title; a style word before the colon picks
  the color: `[box gold: Sign rule]`, `[box red: Common mistake]`,
  `[box green: Check]`, `[box gray]`, `[box outline: Note]` (navy is the
  default; aliases: key/note = navy, tip = gold, warning = red).
  `[box Key idea]` without a colon also works when the words aren't a style.
  Lines inside a box that look like `1.` or `Answers` stay box text.
- **Quick callout** — consecutive lines starting `> ` become one untitled
  navy box: `> **Vocabulary.** The *coefficient* is ...`.
- **Sub-headings** — `## Watch the sign` (navy bold) or `### Smaller`.
- **Labeled paragraphs** — a paragraph that opens with a bold run-in label
  (`**Example A.** Factor ...`, `**Now you try.**`) automatically gets extra
  space above it and is kept with the lines that follow it.
- **Line breaks** — end a line with ` \\` to force a new line inside the
  same paragraph (no paragraph gap). A blank line still starts a new
  paragraph.
- **Divider** — a line of `---` (or `[rule]`) draws a light horizontal rule.

## Spacing controls

- **`--density compact | normal | relaxed | spacious`** (default normal) —
  scales line spacing (1.0 / 1.0 / 1.1 / 1.2), paragraph gaps, the extra gap
  above labeled paragraphs and headings, list-item gaps, gaps around boxes,
  and the gap between problems. `normal` reproduces the previous output
  apart from the new features. Use `compact` to fit a long worksheet on
  fewer pages, `relaxed` / `spacious` for younger students or lesson notes.
- **`--spacing`** — workspace under each problem (none 0 · compact 0.4in ·
  standard 0.9in · large 1.6in · xlarge 2.4in).
- **`--part-spacing`** — workspace under every (a)/(b) sub-part (same
  values; default none). The last sub-part's space counts toward the
  problem's workspace (you get the larger of the two, not both).
- **`[settings density: relaxed, spacing: compact, part-spacing: standard]`**
  — a line right after the title/subtitle that stores these in the file
  (lengths like `1.2in` are allowed). Command-line flags override it.
- **`[meta id: A1.9.4, map: algebra-1, title: "Discounts, Markups, and Tips"]`** —
  machine-readable data for tools (never printed). Commas separate keys; put a value
  that contains commas in "double quotes".
- **`[workspace large]`** (or `none`, `1.5in`, ...) anywhere inside a
  problem overrides `--spacing` for that one problem.
- **`[space]`** on its own line inserts vertical space at that point:
  `[space]` = standard (0.9in), `[space compact|large|xlarge]`,
  `[space 0.5in]`, `[space 2cm]`, `[space 12pt]`, or a negative length
  (`[space -6pt]`) to pull things closer. Directly under a sub-part it
  replaces that part's `--part-spacing`.
- **`[lines 4]`** — 4 ruled writing lines (for written explanations); also
  replaces the part spacing of a sub-part right above it.
- **`[newpage]`** — start a new page. Put it between problems (as the last
  line of a problem it goes after that problem's workspace). Ignored inside
  boxes and grid/columns cells.

## Guided notes / lesson worksheets (recommended pattern)

For "guided worksheet", "lesson", "notes + practice" requests, structure
each section like this (see `example_guided.txt`) instead of writing long
paragraphs with inline "(1) ... (2) ..." steps:

```
[settings density: normal, spacing: compact, part-spacing: standard]

Problem 1. **§4.2 Factoring by Grouping**

[box: Key idea]
One or two sentences of explanation. Then:
(1) First step on its own line.
(2) Second step on its own line.
[/box]

[box gold: Sign rule]
The one rule students trip on.
[/box]

**Example A.** Factor $x^3 + 4x^2 + 3x + 12$.
- **Group:** $(x^3 + 4x^2) + (3x + 12)$
- **Factor each pair:** $x^2(x+4) + 3(x+4)$
- **Check:**
  $$(x+4)(x^2+3) = x^3 + 4x^2 + 3x + 12$$

**Now you try.**
(a) Factor $y^3 + 5y^2 + 2y + 10$.
(b) Factor $3a^3 - 9a^2 - 2a + 6$.
```

- One idea per line; definitions and rules in boxes; each worked-example
  step as a bullet (or `Step N.` line) with the bold label first.
- Practice sub-parts on consecutive lines with `part-spacing: standard`
  (or `large` for multi-step problems) so every part gets work room.
- Read the build report; if a section spills a few lines onto a new page,
  try `density: compact` or `spacing: none` before cutting content.
- In TutorAssist the house format for guided worksheets is
  `guided_template.txt` in this folder: follow its structure.

## Graphs (`[graph] ... [/graph]`)

A block inside a problem, a sub-part, or an answer-key entry. The `[graph]`
and `[/graph]` tags go on their own lines. Inside: optional settings, then one
item per line, in any order. An empty block is a blank grid for students.

```
[graph]
x: -5 to 5
y: -5 to 5
y = 2x - 3 [label: $f$]
g(x) = -x^2 + 4 [red, dashed]
point A (1, -1)
[/graph]
```

**Settings** (`key: value`, all optional):
- `x: -5 to 5`, `y: 0 to 350` — window. Default `-10 to 10` on both. Also
  accepts `-5..5`, `[0, 10]`, `-2pi to 2pi`.
- `step: 1`, `xstep: 2`, `ystep: 50` — grid spacing. Auto by default: one
  line per unit for integer windows 4–24 wide, π-fractions when the bounds
  are π multiples, otherwise a round number. Tick numbers are thinned only as
  much as needed to avoid overlap.
- `grid: off`, `numbers: off` — hide grid lines / tick numbers.
- `xlabel: Hours worked`, `ylabel: Cost (\$)` — default `$x$` / `$y$`;
  `none` hides. Short labels sit at the arrow tips; long labels on a
  first-quadrant graph sit centered along the axes.
- `size: small | medium | large` (1.7 / 3.0 / 4.2 in wide) or e.g. `3.5in`.
  Default medium. Height keeps equal units when the window is roughly square.
- `title: A)` — bold navy caption above the graph.

**Items** (one per line):
- `y = 2x - 3` or `f(x) = x^2 - 4` — plot a function of x.
- `y > -1/2 x + 1` (also `<`, `<=`, `>=`, `≤`, `≥`, `\le`, `\ge`) — shaded
  inequality; `<`/`>` draw a dashed boundary, `<=`/`>=` a solid one.
- `... for -3 <= x < 1` — restrict the domain. Endpoint dots are automatic:
  closed for `<=`, open for `<`. Consecutive restricted pieces share one color
  (= one piecewise function); where a closed and an open dot coincide, the
  closed one shows. One-sided works too: `for x >= 0`.
- `x = 2`, `x < -1` — vertical line / shaded half-plane.
- `point (1, 3)`, `point A (1, 3)` (labeled *A*), `open point (2, 1)`,
  `points (0, 1) (1, 3) (2, 5)` (scatter, no labels).
- `segment P(0, 0) to Q(3, 4)` — endpoint dots, names labeled.
- `line (0, 1) (2, 5)` — infinite line through two points.
- `polygon A(1, 1) B(4, 1) C(4, 3)` — lightly filled; named vertices labeled
  outward (good for transformations: draw ABC and A'B'C' in two colors).
- `circle (0, 0) radius 3`
- `text (4, 5) Region $R$` — free text at a point. Only the first `(x, y)` is the
  position, so the text itself may contain parentheses: `text (4, 5) Age (years)`.

**Options**: a bracket at the END of an item line —
`[red, dashed, label: $f(x)$]`. Colors: `navy blue red green orange purple
gold gray black`; styles: `dashed dotted solid`, `thick thin`; `noshade`
(inequality/polygon without fill); `label: ...` (text or `$math$`, placed
automatically clear of dots and axes). Without a color, curves/lines/shapes
cycle navy → red → green → orange → purple; points and text are black.

**Expressions** (right side of `y =`, and any number in a coordinate,
window, or step): implicit multiplication (`2x`, `3(x+1)`, `(x+1)(x-2)`),
`^` powers, `|x - 2|` absolute value, `sqrt() cbrt() abs() sin() cos() tan()
sec() csc() cot() arcsin() arccos() arctan() ln() log()` (log = base 10)
`exp() floor() ceil()`, constants `pi` and `e`, and LaTeX forms `\frac{1}{2}x`,
`\sqrt{x}`, `\sqrt[3]{x}`, `\cdot`, `\pi`. Functions need parentheses unless
the argument is a single number or `x` (`sin x` is fine). The variable must be
`x`. Undefined points (`sqrt` of a negative, division by zero) leave gaps;
asymptotes and jumps are detected, so `1/(x-1)` and `tan x` draw correctly.
**Pitfall:** `x^(1/3)` is undefined for negative x — use `cbrt(x)` or
`\sqrt[3]{x}` for a cube root.

**Layout**: graph blocks separated only by blank lines sit side by side and
wrap. Three `size: small` graphs fit per row — the pattern for "Which graph
shows ...?" multiple choice (`title: A)`, `title: B)`, ...). A problem that
contains a graph or table is kept on one page as a unit.

Graph items also include `vector (0, 0) to (3, 2)` / `vector A(1, 4) to B(4, 5)` —
an arrow from the first point to the second (names labeled, no dots). For
geometry marks (ticks, angle arcs) use a `[figure]`, with `grid: on` if the
picture needs graph paper.

### Calculus and precalculus items (in `[graph]`)

Each of these draws its curve too — unless the graph already has a `y = ...` line
for the same function, in which case it uses that curve and its color. Options go in
the usual end bracket.

- **Area** — `shade y = x^2 from 0 to 2` (between the curve and the x-axis, with thin
  edges at x = a and b; `[signed]` colors the part below the axis red, `[noedges]` drops
  the edges) · `shade between y = x and y = x^2 from 0 to 1` (also `shade between x and
  x^2 ...`; without `from ... to ...` it uses the outermost crossings in the window) ·
  `[label: $R$]` puts the label in the roomiest spot inside the region.
- **Riemann sums** — `riemann left y = 0.25x^2 + 1 n 4 from 0 to 4`; methods `left`,
  `right`, `midpoint`, `trapezoid`, `upper`, `lower`. Rectangles (or trapezoids) are
  lightly filled and outlined (orange unless you give a color); `[dots]` marks the
  sample points.
- **Slope fields** — `slopefield dy/dx = x - y` draws a short segment of the right slope
  at every grid point (`[step: 0.5]` sets the spacing in graph units, `[density: 2]` =
  two per grid step). Add solution curves with `slopefield dy/dx = x - y through (0, 1)`
  or a later line `solution through (0, 1) (0, -2) [red, label: $y(0) = 1$]` (or
  `solution dy/dx = ... through (0, 1)` on its own). Solutions are integrated with RK4
  in both directions from the point and stop where the slope turns vertical
  (dy/dx = -x/y through (0, 2) gives the upper semicircle).
- **Parametric** — `parametric x = cos(t), y = sin(t) for 0 <= t <= 2pi` (default
  t from 0 to 2pi) · `[arrows]` puts direction arrows along it (`[arrows: 4]` for four)
  · `[dots]` marks the start and end.
- **Polar** — `polar r = 1 + cos(theta) for 0 <= theta <= 2pi` (`θ`, `\theta` or `t`
  work; default 0 to 2pi). The setting `grid: polar` (or `grid: polar 15`) replaces the
  square grid with circles every x step and rays every 30° (15°).
- **Implicit curves** — `implicit x^2/9 + y^2/4 = 1` traces F(x, y) = 0 (marching
  squares on a fine grid): ellipses, hyperbolas, circles, any relation in x and y.
- **Tangent / secant** — `tangent y = x^2 at x = 1` (the tangent line across the window
  with a dot at the point; `[length: 2]` draws only 2 x-units of it; `tangent at x = 1`
  uses the last curve) · `secant y = x^2 from 1 to 3` (the line through both points,
  dotted at each; `[segment]` draws just the chord). A corner or cusp is an error.

```
[graph]
x: -1 to 4
y: -1 to 9
y = x^2 [label: $f$]
shade y = x^2 from 1 to 2 [label: $A$]
tangent y = x^2 at x = 1 [red]
[/graph]
```

**Variables:** these items use `t` (parametric), `theta` (polar) and `x, y` (slope
fields, implicit); everything else under "Expressions" applies.
**Pitfalls:** keep a slope field under ~2,500 segments (the error names a larger step);
`shade` and `riemann` need `from a to b` with a < b; `implicit` draws curves, not
regions — shade with an inequality `y > ...` instead.

## Geometry figures (`[figure] ... [/figure]`)

A to-scale geometry diagram with no axes — the tool for geometry problems.
Same placement rules as `[graph]` (inside a problem, sub-part, or answer;
tags on their own lines; consecutive `[graph]`/`[figure]` blocks separated
only by blank lines sit side by side). Every point is computed exactly in a
coordinate frame, then the whole figure is scaled uniformly to fit `size`,
so angles and proportions are true. Annotations (ticks, arcs, labels) have
fixed paper sizes, so they look the same at any scale. Lines are read top
to bottom; a point must exist before a later line uses it.

```
[figure]
triangle ABC AB=8 angle A=50 angle B=60
side AB 8 cm
side BC $x$ [ticks: 1]
angle A 50°
angle C measure
[/figure]
```

**Settings** (`key: value`): `size: small | medium | large` (1.6 / 2.5 /
3.5 in for the larger of width/height) or `3in`; `title: A)`; `labels: off`
(hide all vertex names); `grid: on` or `grid: 2` (light graph-paper grid,
step in figure units — for counting squares or vectors on a grid);
`rotate: 20` (turn the whole figure counterclockwise, degrees).

**Point names** are a capital letter plus optional digits/primes: `A`, `B'`,
`P1` (renders $P_1$). Names can run together: `ABC` = A, B, C. Lowercase
letters are never point names. `A(2, 3)` or `A (2, 3)` gives coordinates.
A name has one position for the whole figure: shapes may share a point,
but giving an existing name a different position is an error (use a new
name, e.g. `A'`).

**Shapes from coordinates**
- `triangle A(0,0) B(6,0) C(2,4)`, `polygon A(0,0) B(4,0) C(5,3) D(1,3)`
  (also `quadrilateral`, `pentagon`, `hexagon`), or `polygon ABCD` with
  already-defined points. Concave polygons are fine.

**Shapes from measurements** — first vertex at the origin (or `at (x, y)` /
`at P`), first side along the +x axis, the rest counterclockwise above it:
- `triangle ABC AB=5 BC=6 CA=7` (SSS) · `triangle ABC AB=5 AC=7 angle A=40`
  (SAS) · `triangle ABC AB=8 angle A=30 angle B=70` (ASA/AAS) ·
  `triangle ABC sides 5 6 7` (= AB, BC, CA). Any determining set works; the
  solver uses the laws of sines/cosines and errors on impossible input
  (triangle inequality, angles summing to 180° or more). SSA takes the
  acute solution. Angles may be written `angle A=40`, `∠A=40`, `m∠A = 40°`.
- `right triangle ABC legs 3 4` — right angle at the middle letter (B):
  AB = 3 along the base, BC = 4 straight up.
- `rectangle ABCD width 6 height 4` (or `6 by 4`) · `square ABCD side 4`
- `parallelogram ABCD base 7 side 4 angle 65` (angle at A; `height 3` may
  replace `side`) · `rhombus ABCD side 5 angle 60`
- `trapezoid ABCD bottom 10 top 6 height 4` — isosceles by default;
  `offset 0` makes a right trapezoid (offset = how far D sits right of A).
- `regular ABCDEF side 3` (or `radius 2`) — n = number of vertex names.
- **Building on an existing side:** if the first two vertices already
  exist, the shape is built on that segment (length and direction taken
  from it): `triangle ABC AB=4 BC=3 CA=4.5` then `square BAED` puts a
  square on side AB, on the side away from C (vertex order sets the side;
  `[flip]` switches it). A stated length that disagrees with the existing
  segment is an error.
- Per-shape keywords: `at (x, y)` / `at P` (anchor the first vertex),
  `rotate 30` (turn this shape about its first vertex).

**Points and constructions** (drawn as a dot + name):
- `point A (2, 3)` · `A = (2, 3)` · `points A(0,0) B(4,1)`
- `point M midpoint A B` · `point D foot C A B` (foot of the perpendicular
  from C to line AB — altitudes) · `point P from A 5 at 30` (5 units from A
  in the 30° direction) · `point P on A B 0.25` (a quarter of the way from
  A to B) · `point X intersect A B C D` (line AB meets line CD)
- `[hidden]` defines a point without drawing it (a construction helper);
  `[nolabel]` draws the dot without the name; `[label: $A(2,3)$]` replaces
  the name text.

**Lines and curves**
- `segment A B` (endpoint dots, except at shape corners) · `line A B`
  (arrows both ways, extends past A and B) · `ray A B` (from A through B) ·
  `vector A B` or `vector (0, 0) to (3, 2)` (arrow tip at the second point).
  `[label: $\vec u$]` writes a name beside the midpoint.
- `circle O radius 3` (or `diameter 6`, or `circle O through A`; O is put at
  the origin if it doesn't exist yet) · `arc O radius 3 from 0 to 120`
  (degrees, counterclockwise) or `arc O from A to B` · `sector O radius 4
  from 30 to 100` (lightly filled pie slice). A named center gets a dot and
  label (`[nocenter]` skips them).
- `text (2, 3) Region $R$` — free text centered at a point.

**Number lines**
- `numberline from -5 to 5` — a horizontal number line with arrowheads and a tick and
  number at every integer (`step 0.5` / `step 10` for other spacing; `numbers off` for a
  blank line; `at y = -1.5` stacks a second line of the same range below the first).
- On it: `closed point 3` (filled disc), `open point -2` (open circle), `point 1.5`,
  `ray from 3 right` / `ray from -2 left` (thick arrow to the end of the line),
  `segment from -2 to 3`. They go on the most recent number line, are navy unless you
  give a color, and `[label: $a$]` writes text above a point.
- A figure with a number line is 4.5 in wide unless you set `size:`. Number lines in one
  figure share its units — draw lines with different ranges in separate figures.

```
[figure]
numberline from -5 to 5
open point -2
closed point 3
segment from -2 to 3
[/figure]
```

**Side annotations** — `side AB <label> [options]`:
- The label is anything after the names: `side AB 5`, `side AB 8 cm`,
  `side AB $x + 2$`, or nothing (`side AB [ticks: 1]`). `side AB measure`
  prints the true computed length (`5`, `4.5`, `$\sqrt{34}$`, `$3\sqrt{2}$`).
- Labels go outside the shape automatically (true outward side, concave
  shapes included); `[flip]` puts a label on the other side.
- `[ticks: 1|2|3]` congruence tick marks · `[parallel: 1|2]` parallel
  arrows (combine freely).
- If AB isn't drawn yet, `side` draws it.

**Angle annotations** — `angle ABC <label> [options]` (vertex in the
middle) or `angle B <label>` when B is a corner of a shape (uses that
shape's interior angle, reflex included at a concave corner):
- `angle ABC 40°` · `angle B $x^\circ$` · `angle C $(2y+5)^\circ$` ·
  `angle C measure` (prints the true angle, e.g. 70°) · `angle B` alone
  draws an unlabeled arc.
- `right angle ABC` (or `angle ABC right`) draws the square corner mark.
- `[arcs: 2|3]` congruent-angle arcs (`arcs: 0` or `noarc` = label only) ·
  `[reflex]` marks the outside (> 180°) angle.
- The degree sign `°` can be typed directly, in text or inside `$...$`.

**Options** (bracket at the end of a line): the `[graph]` colors (default
stroke is black); `dashed`, `dotted`, `thick`, `thin`; `fill` (light tint
inside a polygon/circle); `flip` (a measured shape: mirror it below its
base; a side label: other side); `lengths` / `angles` on a shape (label
every side / interior angle with its computed value — for answer keys);
`nodots`; `hidden`; `nolabel`; `label: ...`.

**Guidelines**
- Build shapes from the problem's actual numbers so the picture is honest;
  if a figure is deliberately "not drawn to scale", say so in the problem.
- Don't let a figure give away the answer: label the unknown (`$x$`) in the
  question; `measure` / `lengths` / `angles` belong in the answer key.
- Inside `[columns]` or `[grid]` cells, use `size: small`.

## Physics diagrams (`[diagram] ... [/diagram]`)

Mechanics pictures built from the problem's numbers. Same placement rules as
`[figure]` (inside a problem, sub-part or answer; consecutive picture blocks
separated by blank lines sit side by side). Every position is exact in the diagram's
own units (meters, or whatever the problem uses) and the whole picture is scaled
uniformly so its larger side is `size`; arrowheads, hatching, spring coils, marks and
label text keep fixed paper sizes. Lines are read top to bottom: a surface or object
must exist before a later line puts something on it.

```
[diagram]
incline angle 30 base 6
block A on incline at 0.45 [label: $m$]
force on A down length 1.8 label $mg$ [components: $mg\sin\theta$ | $mg\cos\theta$, angle: $\theta$]
force on A normal to incline length 1.56 label $F_N$ [from surface]
force on A along incline up length 0.9 label $f_s$ [from surface, red]
[/diagram]
```

**Settings:** `size: small | medium | large` (1.8 / 3.0 / 4.2 in) or `3in`; `title:`;
`fbd: on` — a free-body diagram: every block / ball becomes a dot, forces start at the
dot, and surfaces, ropes and pulleys are not drawn (their directions still count).

**Surfaces** (hatched on the solid side)
- `ground` (at y = 0, as wide as the scene) · `ground at y = -1` · `ground from (-4, 0) to (6, 0)`
- `wall at x = 0` (hatch away from the scene; `[flip]` swaps; `from y = 0 to 4`) ·
  `ceiling at y = 5` (`from x = -2 to 2`). A second wall is `wall2`; a bare `wall` in a
  rope/spring line means the nearest one.
- `table from (-4, 2) to (0, 2)` — a table top with legs.
- `incline angle 30 base 6` (or `height 3`, `length 7` = the slope) `[at (x, y)]` —
  a right-triangle ramp rising to the right from its bottom-left corner, with the angle
  marked at the base (`[label: $\theta$]` replaces the 30°); `[flip]` rises to the left.
  Name it to have two: `incline L angle 25 base 4`, then `on incline L`.

**Objects** — a name (A, B, m1, ...) is optional; it is printed inside unless
`[label: $m_1$]` replaces it or `[nolabel]` hides it.
- `block A [width 1.2 height 0.8] at (2, 0)` — `at` is the bottom centre (where it
  rests). Default 1.2 by 0.8 — give sizes for scenes much larger or smaller than ~6 units.
- Placement on a surface: `on incline at 0.45` (fraction of the slope from its bottom;
  the block sits rotated flat on it) · `on ground at x = 2` · `on table at x = -2` ·
  `on bar at 4` · `in fluid depth 0.6` (top face 0.6 below the surface) ·
  `floating 0.6` (60% submerged) · `on path at 45` (on a circle path, degrees).
- `cart C ...` (a block on two wheels), `ball A radius 0.3 at (x, y)` (`at` = centre),
  `dot A at (x, y)` / `particle A` (a point mass), `object B on path at 45` (a ball).
- `pulley P radius 0.4 at (x, y)` (hangs from a ceiling above it) ·
  `pulley P at top of incline` · `pulley P at end of table` — placed so a rope from
  the block on that surface runs parallel to it, with a bracket to the corner.
- `rope A to P` / `rope P to B` / `rope A to B` / `rope A to ceiling` /
  `rope A to (x, y)` — straight, leaving a block from the face toward the other end and
  tangent to a pulley (over the top; `[under]` goes below). Two ropes on one pulley wrap
  over it.
- `hanging B below P length 2 [left|right]` — a block hanging from pulley P (the rope
  is drawn too; without left/right it takes the free side: left first, so an Atwood
  machine is `hanging A ...` then `hanging B ...`; write the table rope first for a
  table-edge pulley) · `hanging B below A length 1` · `hanging B from (x, y) length 2`.
- `spring from (x1, y1) to (x2, y2) coils 8` · `spring A to wall` · `spring A to B` ·
  `spring ceiling to M` — zigzag with straight end leads; `[compressed]` / `[stretched]`
  change the coil look, `[label: $k$]` names it.
- `pendulum B from (0, 4) length 3 angle 25` — pivot with a ceiling mark, string, bob B,
  dashed vertical and the angle (positive = bob to the right); `[label: $\theta$]`,
  `[swing]` (dotted arc of the swing).
- `projectile v0 20 angle 40 [g 9.8] [from (0, 0)] [steps 8] [velocity at t = 0, 1.31, 2.62]`
  — the true parabola to landing (y = 0, or `land at y = -5`), dots at equal time steps,
  green velocity arrows at the given times (`[components]` adds dashed vx / vy;
  `[vlabels: $\vec v_0$ | | $\vec v$]` names them in order), the launch angle, and
  `[range]` / `[height]` dimension lines with the computed values (`[range: $R$]` to
  write your own). Arrow length per m/s is automatic (`[vscale: 0.2]` to set it).
- `circle path O radius 3 [at (x, y)] [cw]` — a dashed circular path (named centre O).
- `bar from (0, 0) to (6, 0) pivot at 2` — a beam with a fulcrum under the pivot
  (`thickness 0.2` in units; default 6 pt on paper). Name it to have two.
- `fluid tank width 4 height 3 level 2.2 [at (x, y)]` — open container with water;
  objects `in fluid` look submerged.
- `pipe from width 2 to width 1 [length 8] [at (x, y)] [rise 1] [flow]` — two pipe
  sections with a taper; `[flow]` draws arrows whose lengths follow continuity
  (v ∝ 1/width²); `[labels: $v_1$ | $v_2$]`.
- `axes on A [along incline] [length 1.5]` — dashed x/y axes through the object
  (tilted with the incline; `[labels: $x$ | $y$]`). Drawn in `fbd: on` too.

**Forces** — `force on A <direction> length 2 label $F_N$ [options]` (the label can also
be `[label: ...]`). `velocity on A ...` (green) and `acceleration on A ...` (purple)
work the same way. Directions: `dir 120` (degrees from +x), `up`, `down`, `left`,
`right`, `along incline up|down`, `normal to incline`, `into incline`, `toward B`,
`away from B`, `toward (x, y)`, `toward center` (object on a path), `toward pivot`
(pendulum bob), `along rope`, `tangent [cw]` (a bare `velocity on B` for an object on a
path is tangent). On a bar, say where: `force on bar at 5 down length 1.5 label $F_2$`.
- Arrows start at the object's centre; `[from surface]` starts at the contact point
  (normal force, friction), `[from edge]` at the object's edge in the arrow's direction,
  `[push]` ends the arrow at the object (a push from outside). On a bar the tail sits on
  the bar's face (`[push]`: the tip does).
- `[components]` draws dashed parallel / perpendicular components (along the incline the
  object sits on, else x / y; `[components: xy]` forces x / y) with dotted completion
  lines; `[components: $mg\sin\theta$ | $mg\cos\theta$]` labels them (parallel / x first);
  `[angle: $\theta$]` marks the angle between the force and its nearer component.
- `[lever arm]` (on a bar with a pivot) draws the perpendicular distance from the pivot
  to the force's line of action: a dimension line along the bar for a perpendicular force,
  else the dashed line of action, the perpendicular and a right-angle mark; labeled with
  the computed distance or `[lever arm: $r$]`.
- Labels sit beside the arrow tip, moved automatically off other labels, arrows and
  surfaces. Colors / `dashed` / `thick` work as in `[figure]`.

**[figure] items work here too:** `point`, `segment`, `vector (3, 0.5) to (4.5, 0.5)`,
`line`, `ray`, `text (0, -0.6) $\mu_k = 0.3$`, `angle`, `circle`, `arc`, ... Object
names (A, B, P) are points there, so `segment A B` joins two objects' centres.

**Pitfalls:** units are the diagram's own — a 40 m projectile and a 1.2-unit block in
one diagram make a tiny block; one object per name; put `rope A to P` before
`hanging B below P` for a table-edge pulley; `along incline` / `normal to incline` use
the incline the object sits on (else the last incline); a diagram with many objects at
`size: small` crowds its labels — use medium or large.

## Geometry solids (`[solid] ... [/solid]`)

One solid per block, drawn from its real dimensions with hidden edges dashed. Same
placement rules as `[figure]`; blocks separated by blank lines sit side by side
(`size: small` fits three or four across). The solid sits on the xy-plane with x to
the right, y going back and z up.

```
[solid]
cone radius 2 height 4
label height $h$
label radius $r$
label slant $\ell$
right angle at base
[/solid]
```

**Solids**
- `box length 4 width 3 height 2` (also `cuboid`, `rectangular prism`) · `cube side 3`
- `prism base triangle 3 4 5 height 6` (the base's three sides) · `prism base regular 6
  side 2 height 5` · `prism base square 3 height 5` · `prism base rectangle 4 3 height 5`
- `pyramid base square 4 height 5` · `base rectangle 4 3` · `base regular 6 side 2` ·
  `base triangle 3 4 5` — apex above the base's centroid.
- `cylinder radius 2 height 5` · `cone radius 2 height 4` · `sphere radius 3` (dashed
  back half of the equator) · `hemisphere radius 3` (dome up) ·
  `frustum radius 3 top 1.5 height 4`. `diameter 4` may replace `radius 2`.

**Vertex names** (`labels: on` prints them): the base counterclockwise from the
front-left corner — A, B, C, D for a box (front-left, front-right, back-right,
back-left), then the top in the same order (E above A, F above B, ...); a pyramid's apex
comes last (E on a square pyramid, D on a triangular one).

**Annotations**
- `label length 4 cm` (edge AB) · `label width 3 cm` (BC) · `label height 2 cm` (a
  visible vertical edge; for a cone / pyramid / frustum the dashed altitude) ·
  `label side $s$` · `label edge AB 5` · `label radius 2` (on the top of a cylinder, the
  base of a cone — dashed when that face is hidden) · `label diameter 6` · `label top 1.5`
  (frustum) · `label slant $\ell$` (cone / frustum: the right silhouette edge; pyramid:
  apex to the middle of the front base edge). Without text the true value is printed.
- `dashed height` — the altitude (cone, pyramid, frustum, hemisphere; a cylinder's axis).
- `right angle at base` — the mark where the altitude meets the radius (or the slant
  foot on a pyramid); draws them if needed.
- `cross section at height 2 [label: $A$]` — a shaded, dashed slice parallel to the base
  (true size: scaled for a pyramid / cone, the right circle for a sphere, whose height is
  measured from its centre).
- `net` — draw the flattened net instead (box, cube, prism, pyramid, cylinder, cone);
  `label length / width / height / radius / slant` mark its edges.

**Settings:** `view: oblique` (cabinet: depth at 40°, half length; default for
polyhedra) · `view: isometric` · `view: front` (0, 20; default for round solids) ·
`view: 30, 20` (azimuth, elevation, degrees) · `size:` (1.6 / 2.2 / 3.2 in) · `title:` ·
`labels: on`.

**Pitfalls:** oblique views draw circles as slanted ellipses — keep round solids on the
default view; label text is placed outside the solid, so long labels may need a wider
row; isometric views of cubes put the hidden back corner on top of the front one.

## 3-D graphs (`[graph3d] ... [/graph3d]`)

Surfaces, planes, points, vectors, lines, curves and solids on x, y, z axes. Every face
and segment is depth-sorted (painter's algorithm), so a surface hides the axis inside
it and planes and slices overlap the right way. Same placement rules as `[graph]`.

```
[graph3d]
x: -2 to 2
y: -2 to 2
surface z = x^2 + y^2
point A (1, 1, 2) [drop]
[/graph3d]
```

**Settings:** `x: -3 to 3`, `y: ...`, `z: ...` (default -3 to 3; z fits the surface, and
solids fit themselves) · `view: 125, 25` (azimuth, elevation; the default puts x toward
the reader, y to the right, z up) · `size:` (2.0 / 3.0 / 4.2 in) · `box: on` (a frame
with ticks on its front edges instead of axes through the origin) · `grid: on` (grid on
the floor, or on the back walls with `box: on`) · `samples: 25` · `numbers: off` ·
`xlabel: ...` (also `ylabel`, `zlabel`, `none`) · `aspect: equal | cube` (default:
equal units, except a surface or very unequal ranges get a cube-shaped frame) · `title:`.

**Items**
- `surface z = x^2 + y^2` — a shaded mesh in a light colormap, clipped to the z window;
  `[samples: 30]`, `[mesh]` (wireframe only), `[opacity: 0.8]`, a color for one hue.
- `plane 2x + y - z = 4` — the part inside the window, translucent (`[label: ...]`).
- `point A (1, 2, 3)` — `[drop]` adds dashed lines down to the xy-plane and across to
  the x- and y-axes; `[nolabel]`.
- `vector (0, 0, 0) to (2, 1, 3) [label: $\vec v$]` (or `vector (2, 1, 3)` from the origin).
- `line through (1, 0, 2) dir (1, 2, -1)` (also `line (0,0,0) to (1,2,3)`) — clipped to
  the window; `[arrows]`.
- `curve x = cos(t), y = sin(t), z = t/4 for 0 <= t <= 4pi` — `[arrows]`.
- `sphere center (0, 0, 0) radius 2` — wireframe (back arcs dotted).
- `text (1, 2, 3) $P$`.

**Solids of revolution** (their own frame: x right, y up, z toward the reader, so the
region lies in the page and the solid sweeps out of it; don't mix them with surfaces):
- `revolve y = sqrt(x) from 0 to 4 about x-axis` — the region between the curve and the
  x-axis, its mirror image, the translucent solid, the dash-dot axis with a turning arrow,
  and one representative disc / washer (at 62% of the interval, or `[slice at x = 2.5]`;
  `[noslice]` for none; `[radii]` or `[radii: $R$ | $r$]` marks the radii).
- Axes: `about x-axis`, `about y = -1`, `about y-axis`, `about x = 5`. With a vertical
  axis the slice is horizontal (`[slice at y = 2]`), or `[shell at x = 1.5]` for a shell.
- `washer between y = x and y = x^2 from 0 to 1 about x-axis` (= `revolve between ...`).

**Known cross sections** (z up, base region on the floor, slices perpendicular to x):
`cross sections square on region between y = sqrt(x) and y = 0 from 0 to 4 [n: 5]` —
shapes `square`, `semicircle`, `equilateral`, `isosceles-right` (leg on the base;
`[hypotenuse]` for hypotenuse on the base), `rectangle height 2`; 1–12 slices (default 5)
and a dashed outline of the solid they build.

**Pitfalls:** big `samples` values slow compiling (25 is plenty; four 25-sample surfaces
compile in about 8 s); a revolve's curves must be defined on the whole interval; tick
numbers are kept to about five per axis, and the depth axis of a revolve picture has none.

## Compact layouts (`[grid N]` and `[columns N]`)

For short problems (solve an equation, evaluate, simplify) that would waste
space as full-width "Problem N." blocks. Put a layout tag on its own line
before the problems and a closing tag after them. Problems inside use the
normal markers (`1.`, `Problem 1.`, `*5.`, …) but render with a compact
inline number ("**1.** $2x+3=11$") instead of a "Problem 1." header line,
and inline math is display-size there, so `\frac` fractions are full size.

```
[grid 4]
1. $x + 7 = 12$
2. $3x = 21$
...
16. $0.5x + 1.5 = 4$
[/grid]

[columns 2]
17. Solve for $y$: $2x + 3y = 12$.
18. Solve and check: $5(x - 1) = 3x + 7$.
[/columns]
```

- `[grid N]` (N = 1–4) — a boxed table read left to right, N cells per row;
  16 problems in `[grid 4]` make a 4×4 sheet. A row never splits across a
  page, but the grid can break between rows. Options after the number:
  `plain` (no borders), `space: none|compact|standard|large` (workspace in
  each cell; default = the `--spacing` flag). Example: `[grid 4, space: compact]`.
- `[columns N]` (N = 1–4) — problems flow top-to-bottom down N balanced
  newspaper columns with a light rule between them; each problem stays in
  one piece. Options: `norule`, `space: ...`. Good for short problems of
  mixed length, sub-parts, and small figures.
- More than 4 columns is an error. `[columns 1]` returns to normal layout.
- The closing tag is optional: a layout runs until `[/grid]` /
  `[/columns]`, the next layout tag, or the Answer Key. A tag right after
  the title/subtitle lays out the whole worksheet that way.
- Mix freely: a grid of drill problems, then normal "Problem N." word
  problems, then a `[columns 2]` section.
- **Answer key:** answers to problems that sat in a grid/columns block are
  packed N across in the key automatically. Answers can also be wrapped in
  their own `[grid N]` / `[columns N]` block.

## Tables (`| pipe |` rows)

Consecutive lines starting with `|` form a table (the leading `|` is
required; a blank line ends the table):

```
| Months ($m$) | Cost ($C$) |
|:------------:|-----------:|
| 1            | \$40       |
| 3            |            |
```

- A second row of dashes makes row 1 a shaded navy header and sets
  alignment per column: `:---` left, `:---:` center, `---:` right (default
  center). Without a dash row there's no header — use that for horizontal
  tables of values like `| $x$ | $-1$ | $0$ | $1$ |` / `| $y$ | | | |`.
- Cells take everything a normal line does: `$math$`, `**bold**`, `\$`.
  A pipe inside math is fine (`$|x|$`); a literal pipe in text is `\|`.
- Empty body cells are widened and heightened as student write-in space.
- Long text columns wrap automatically to the page width.
- Tables work in problems, between sub-parts (lettering continues), and in
  the answer key — an answer line can start with one: `3. | $x$ | $1$ |`.
- Small tables, graphs, and figures shrink automatically to fit a narrow
  column or grid cell (never enlarged).

## Style conventions (from established tutoring materials)

- Navy (`#19468C`) bold headers and boxed answer key, gold (`#B8892B`) star
  for challenge problems, US Letter, Palatino-family text (`mathpazo`) with
  `microtype` (`protrusion=true,expansion=false`).
- Running header on every page: title on the left, page number on the right,
  thin rule underneath — matches the website's per-page header.
- Each problem is kept together on one page when it fits (a problem taller
  than a page flows onto the next one instead of being cut off); the answer key box uses `tcolorbox`'s `breakable` option so it
  flows cleanly across pages instead of the website's per-page-box logic.
- `pdflatex` is run twice per file (stable layout).
- Original problems only — never copied from College Board, MySAT, or
  textbook sources. Base difficulty/style on them, don't reproduce them.
- All answers computationally verified before delivery.

## Files
- The generator is built into TutorAssist; there is no script in this folder.
- `guided_template.txt` — TutorAssist's house format for a guided worksheet:
  per topic a titled problem with a key-idea box (and a gold rule box when a rule
  trips students up), worked examples as bold-labeled bullets with a check, a
  **Now you try.** block of (a)/(b)/(c) parts, and a worked Answer Key per part.
  Read it before writing any guided worksheet.
- `example_input.txt` — a minimal worked example (title, MCQ, sub-parts,
  a starred problem, currency, and an answer key).
- `example_graphs_tables.txt` — graphs and tables in context: a fill-in
  table of values with a blank grid, a row of three multiple-choice
  inequality graphs, a piecewise function with sub-parts, a word-problem
  table, and an answer key containing a graph. Read it before writing a
  worksheet that needs either feature.
- `example_guided.txt` — a guided-notes lesson: titled problems, a key-idea
  box with `(1)` steps, a `>` vocabulary callout, a `Step N.` worked example
  with centered math continuation lines, a red "common mistake" box, a `##`
  heading, bullets, `\\` line breaks, a `---` divider, `[space]`,
  `[lines 3]`, `[workspace none]`, and a `[settings ...]` line. Read it
  before writing any lesson-style or guided worksheet.
- `example_figures_layouts.txt` — a `[grid 4]` drill block, SAS/ASA
  triangles with angle labels, a parallelogram with parallel marks, a
  trapezoid with a dashed altitude and right-angle mark, a `[columns 2]`
  section with tick-marked isosceles and right triangles, and a compact
  answer key. Read it before writing a worksheet with figures or compact
  layouts.
- `example_diagrams_3d.txt` — every newer picture in one worksheet: an incline with
  weight components and its free-body diagram, an Atwood machine, a table-edge pulley,
  a spring, a projectile with velocity vectors, a pendulum, circular motion, a torque
  beam with lever arms, a fluid tank, a pipe, a box / cylinder / cone / pyramid / sphere
  and a net, a 3-D surface and vector, a washer solid of revolution, square cross
  sections, a Riemann sum, area between curves, tangent and secant lines, a slope field
  with a solution, polar, parametric and implicit curves, and a number line. Read it
  before writing physics, solid-geometry or calculus pictures.
