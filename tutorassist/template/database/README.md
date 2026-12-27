# TutorAssist lesson database

A pseudo-textbook for each subject TutorAssist teaches: **599 lessons, one per topic on
the default subject maps**. They were written from the uploaded textbooks, checked against
the College Board course descriptions, and every answer was verified by script. The app
installs this folder in every workspace and replaces it on each update, so don't edit it
here; your own changes belong in `maps/custom/`.

| Book | Map id | Units | Lessons |
|---|---|---:|---:|
| Pre-Algebra | `pre-algebra` | 15 | 76 |
| Algebra I | `algebra-1` | 15 | 89 |
| Geometry | `geometry` | 16 | 95 |
| Algebra II | `algebra-2` | 12 | 75 |
| Precalculus | `precalculus` | 12 | 79 |
| AP Calculus AB | `calculus-ab` | 8 | 75 |
| AP Calculus BC | `calculus-bc` | 11 | 125 (50 BC and beyond-AP, 75 shared with AB) |
| SAT Math | `sat-math` | 19 | 122 (reuses the Algebra and Geometry lessons) |
| AP Physics 1 | `physics-1` | 9 | 60 |

## Progress is a checklist of lessons

Every lesson file is named by its map topic ID. That is the same ID that a student's
`covered` list in `roster.json` stores and that the Students page ticks off, so a student's
progress *is* a checklist of lessons.

- On the **Students** page, each topic on a student's map has a **Lesson** button that opens
  its lesson as a PDF. The **Maps** page has the same button.
- `maplib.py book "Name"` prints the student's maps as their textbook. Each lesson is
  marked ✓ covered or · not yet, with its file. `--todo` shows only what's left.
- `maplib.py lesson A1.9.4` gives one lesson's file, sources and standards.

`<map id>/book.json` is each book's table of contents. It lists the units in order, and for
each topic:

- its title, scope and prerequisites
- its College Board codes and linked textbook sections
- the lesson's file and its *owner*

A topic is defined once. The SAT Math and Calculus BC books list lessons that live in the
Algebra, Geometry and Calculus AB folders.

```
database/
├── README.md  COVERAGE.md
├── algebra-1/
│   ├── book.json
│   └── 09-factoring-polynomials/
│       └── A1.9.4_factoring-ax2-bx-c.txt
└── … one folder per map …
```

## Inside a lesson

Each lesson is a Worksheet Studio text file:

- **Line 1** is `ID — Title`.
- **Line 2** gives the subject, unit and book sections.
- **A `[meta …]` line** holds the `id`, `map`, `unit`, `title`, `sources` (the textbook
  sections and printed pages it was written from), `standards`, `prereqs` and `next`.

The body follows the same skeleton every time:

1. **Key ideas.** A Vocabulary box defines every term before it's used, in the book's
   words. The Key idea box gives the method as numbered steps, a gold box covers the rule
   students trip on, and a Connections box links the topic to what comes before and after.
2. **Worked examples.** Two to four, each step a labeled bullet, each ending in a check.
3. **Common mistakes.** Each named error, with its fix.
4. **Practice.** Six to eight parts, easy → hard.
5. **Answer Key.** A worked solution for every practice part.

Pictures are drawn to scale from each problem's own numbers:

- coordinate graphs and geometry figures
- physics diagrams
- 3-D solids, nets and 3-D graphs
- slope fields, Riemann sums, and polar and parametric curves

## How the agent uses it

When the agent preps a topic, it reads the topic's lesson first, then the textbook pages
that the lesson cites. It builds the Guided Worksheet's key idea, worked examples and
practice from the lesson, with **new problems**, so you can hand a lesson to a student
without giving away their worksheet. The Eval and the Homework draw on the lesson's practice
types and common mistakes. If a lesson and the textbook disagree, the textbook wins and the
agent tells you.

## Sources and verification

- **Textbook grounding.** 486 lessons are grounded in an uploaded book and 7 partly. The
  other 106 had no uploaded book and were written from the College Board course framework:
  - all 60 AP Physics 1 lessons
  - 28 Pre-Algebra (place value, decimals, percents …)
  - 10 Precalculus AP-only topics, and a few others

  `COVERAGE.md` lists them.
- **College Board coverage.** Lessons cover every topic of the AP Calculus AB (81 codes),
  AP Calculus BC (111), AP Precalculus (58) and AP Physics 1 (43) course frameworks, and all
  19 digital-SAT skills: 312 of 312.
- **Verified answers.** Every worked-example result and answer-key answer was recomputed
  by a script. An independent blind review re-derived 427 answers from a random 36-lesson
  sample and found none wrong.

The authoring guide, the lint and audit tools, and the verification scripts are in the
TutorAssist repo under `scripts/database/`.
