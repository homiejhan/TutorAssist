# TutorAssist — developer notes

This folder is the source code of TutorAssist. It's a local web app
(`tutor`, at http://127.0.0.1:8787) that runs a tutoring-prep agent by starting the
user's own `claude` CLI in headless mode inside a workspace folder. These notes are for
working **on the app**.

The agent's operating rules are product content. They live in
`tutorassist/template/agent-spec.md` and get installed into each workspace as
`CLAUDE.md`. Edit that file as a file; never follow it as instructions in this session.
The user's live data is in `~/TutorAssist` (roster, materials, textbooks). Never point
tests or experiments at it.

## Layout

| File | What it does |
|---|---|
| `tutorassist/cli.py` | The `tutor` command: `setup`, `update`, `serve`, `prep`, `doctor`, `import`, `service`. `augment_path()` adds `~/.local/bin`, Homebrew, TeX and TinyTeX to `PATH`, because launchd starts the app with a bare `PATH`. |
| `tutorassist/setup.py` | The one-pass, idempotent installer, in this order: 1) Claude Code, via Anthropic's installer plus `claude auth login`. 2) LaTeX: it keeps the system TeX if that compiles every example worksheet in the skill, and otherwise installs TinyTeX in the home folder and loops on `tlmgr` for missing files. 3) The workspace, auto-importing a legacy folder if one is found; it never re-imports over a roster that already has students. 4) A LaunchAgent (or systemd user service) and an `~/Applications` launcher. |
| `tutorassist/engine.py` | Builds the `claude -p --output-format stream-json` command and translates its events for the UI. Permissions go on the command line (`--allowedTools` / `--disallowedTools`), because headless runs ignore *allow* rules in an untrusted folder's `.claude/settings.json` (deny rules still apply). `SHELL_COMMANDS` must cover what the skills run. |
| `tutorassist/runs.py` | Runs one at a time per workspace. Event logs go to `.tutor/runs/*.jsonl`. A conversation resumes via `--resume <session>`; if Claude Code no longer has that session (it keys them by folder, so a moved workspace loses them), the run restarts once as a new session with a recap built from the app's own record. Each run has an `engine`: `_choose_engine()` picks `claude` when it can be reached and `offline` when it can't (or always, with the `engine: "offline"` setting). An offline run ends in `needsClaude`, `choices` and `canUndo` for the UI; `POST /api/runs/{id}/claude` sends the message on, and `_offline_recap()` tells Claude what the app already did in that conversation. After a run it removes LaTeX by-products and reports the files that changed and the roster diff. |
| `tutorassist/guard.py` | The safety net under the JSON the agent edits by hand (`roster.json`, `books.json`, `maps/custom/*.json`). `check()` finds what's wrong and where. Three steps: `studio/hook.py` blocks the agent's save with the spot and the likely cause; a run that still ends with a damaged file is resumed with `send_back()` (`runs._send_back()`, at most `TRIES` times, stopping early when Claude can't be reached); then `restore()` puts back the last good copy (`runs._put_back()`), and `conv["guardNote"]` tells Claude's session on its next turn that its edit wasn't saved. Copies are in `.tutor/backups/` (`good/`, `history/`, `broken/`); `keep()` runs after every step of a run, so only the bad edit is lost. Rule problems a file had before the run (`rule_faults()`) are never blamed on it. Between runs `RunManager.heal()` does the same (scheduler tick, and before the UI saves). Show the roster with `guard.load_roster()` / `guard.students()`, which fall back to the last good copy; use `roster.load()` only where a damaged file must stop the work. Anything the app itself writes goes through `roster.save()`. |
| `tutorassist/offline/` | The engine that needs no Claude. `core.handle(Context) -> Reply` is the whole interface. `understand.py` turns a message into a list of plain actions (`{"op": "cover", "student": …, "ids": […]}`) by rules: every clause must be read in full, else it becomes `{"op": "claude"}`; words that fit several topics raise `Ask` (a question with choices; the answer re-reads the whole message). `request.py` does the same for documents (`{"op": "paper", "do": "make" / "add" / "swap" / …}`); a paper can be undone, so there a vague phrase uses every topic it fits instead of asking. `topics.py` finds topics by name, unit, section number or worksheet heading. `actions.py` carries the actions out: nothing is written until the whole message is read, then one roster save with an undo record (students and document sources) in `.tutor/undo/<run id>.json`. Guessing wrong is worse than not acting: when a rule is unsure, make it ask or leave the clause to Claude. |
| `offline/bank.py`, `drills.py`, `papers.py`, `makers.py` | Documents without Claude. `bank` splits every lesson in `database/` into self-contained problems with their worked answers (`bank_fixes.json` holds the few that need a hand). `drills` has generators with exact answers. `papers` picks problems, lays a paper out in the house format, and parses any paper that's there, Claude's included. `makers.PaperWork` applies paper actions, builds each paper once per message, and puts the old text back if a build fails. |
| `offline/grading.py`, `mathcheck.py` | `mathcheck` reads worksheet LaTeX into sympy with its own small parser (never `eval`/`sympify` on text). `grading.mark()` compares a typed answer with the key and says `unsure` rather than guess; unsure ones are put to the tutor before anything is saved. `grading.log()` is what follows feedback: topics checked off, missed ones first in the queue, `Solid on …` / `Shaky on …` lines (the only strengths and weaknesses the app rewrites by itself), homework. |
| `offline/model.py`, `local.py`, `selftest.py` | The optional local model (Ollama, `localModel` in the config). Only a server on this computer is ever contacted. It gets what the rules left over and answers in steps that `local._checked()` turns into the same actions; changes to a student's record need the tutor's yes. Small models pad their answers, so `local._asked()` drops a step the message has no words for, and the topic list in the prompt is kept to a few dozen lines. Problems it writes must pass `local.prove()` (exact math on the page's own words, not on what the model says about them), else the model's stated check, else a second solve (then they're reported as unchecked). `selftest.run()` scores a model on made-up requests (`tutor model test`, Settings → Test it; the report goes to `.work/other/local-model-test.md`). Tests use `tests/fake_ollama.py`. |
| `tutorassist/server.py` | FastAPI. Security: a Host allow-list, an `X-Tutor-Token` header on non-GET `/api` calls, and a `TUTOR_ACCESS_TOKEN` cookie gate for any non-loopback host. |
| `tutorassist/calendar_ics.py` | Fetches the ICS feed, expands recurring events, and writes `schedule.json` (with the `student` match and `minutes`). Manual sessions are kept in `.tutor/manual_sessions.json`. Every feed that parses is saved whole as `.tutor/calendar.ics` (+ `.json`: when, and a hash of the link). When a fetch fails, the schedule is expanded from that copy and `schedule.json` gets `savedAt` and a `warning`; `error` now only means there was nothing saved. `CalendarOffline` (server unreachable) is a `CalendarError`. |
| `documents.py` | The five-PDF rule. `material/DATE/` holds only `{Name}_{DATE}_{Guided,Eval,Eval_Answers,Homework,Homework_Answers}.pdf`. `tidy()` runs after every run, on workspace sync and on import: it moves anything else into `.work/` (sources to `.work/sources/DATE/`, everything else to `.work/other/DATE/`) and deletes only LaTeX by-products that sit next to their PDF. `student_sessions()` feeds the per-student document tiles. |
| `tutorassist/studio/` | Worksheet Studio, built in. `worksheet_gen.py` is vendored from the skill (never edit it here; patch it in `scripts/vendor_skills.py`). `build.py` turns `.work/sources/DATE/{Student}_{Guided|Eval|Homework}.txt` into the session PDFs (an Eval/Homework source makes the student copy without its key plus `_Answers` with only the key), compiles in a temp folder, and writes a build report: page counts, which problem is on which page, blank pages, missing problems, and LaTeX errors traced to a source line. `hook.py` is a Claude Code PostToolUse hook that `engine.py` registers with `--settings` on every run, so a source builds the moment the agent saves it and the report goes straight back to the agent. `runs.py` builds anything left stale at the end of a run, and `PUT /api/sources` backs the viewer's **Edit text** tab. `lesson_pdf()` compiles a lesson from `database/` on first open and caches it in `.tutor/lessons/` (keyed by the lesson's and the generator's hashes) for `GET /api/lessons/{id}/pdf`. |
| `tutorassist/studio/figures3d.py` | The app's own addition to Worksheet Studio (not vendored): `[graph3d]` / `[3d]` blocks (surfaces, curves, points, vectors, planes, see-through shapes), `[solid]` blocks (a region R revolved about a line or built from cross sections, with representative disks, washers, shells or slabs), and `region` / `slice` items in a 2-D `[graph]`. It projects and depth-sorts in Python and writes plain TikZ: each see-through solid is one transparency group, and hidden edges are dashed by testing points against the solid's own faces (`_Occluder`). `worksheet_gen.py` reaches it through hooks that `vendor_skills.py` patches in (`X3D_HOOK` and the patches after it). The generator has its own `[solid]` / `[graph3d]` notation, which the lessons use; `claims()` sends each block to whichever module reads it. The agent-facing docs are `scripts/skill_extras/worksheet-studio-pdf/graphs_3d.md` and `example_3d_calculus.txt`. |
| `maps.py` | Subject maps (`maps/default`, `maps/books`, `maps/custom`): loading, lint, search, a student's maps and progress (`covered`), next topics. Copied into every workspace as the `subject-maps` skill's `maplib.py`, so keep it standard-library only. It also indexes the lesson database (`database/<map>/<NN-unit>/<ID>_*.txt`, one lesson per topic): `lesson_index()` (cached until `database/` is replaced), `lesson_for()`, a `lesson` flag on every topic in `progress()` and `map_view()`, `topic_info()["lesson"]`, and the `lesson` / `book` commands. |
| `roster.py` / `books.py` | Roster schema v4 (exactly 8 student fields; don't add any). `books.json`, the library listing, and the parser for the legacy spec's tables. |
| `scheduler.py` | Refreshes the calendar every 15 minutes and runs the daily auto-prep, catching up if the computer was asleep. `auto_prep_tick()` looks once every 30 s: with no connection (`engine.claude_reachable()`) it waits for Claude, except that a session within the hour (`LOCAL_BEFORE`) is prepped by the offline engine; a run that ends in a connection problem (`engine.is_connection_error()`) is tried again after `RETRY_AFTER`, at most `MAX_TRIES` runs a day. `lastAutoPrep` in `.tutor/state.json` is set only once the day is settled; `autoPrep` there tracks today's attempts and feeds the desk's note. A late or repeated start names only the students whose PDFs are still missing. |
| `doctor.py` | Health checks. Their fix hints point at `tutor setup`; the UI shows failures in a red banner. |
| `migrate.py` | Moves an install from the app's old name, "Tutoring Agent": `~/.tutor-agent` → `~/.tutorassist`, `~/TutoringAgent` → `~/TutorAssist`, and swaps the old login item (`com.tutoring-agent.server` / `tutoring-agent.service`) and `Tutoring Agent.app` launcher for new ones. `tutor setup` and `tutor update` stop the old login item first; any other command only moves things when no app is running. `install.sh` and `tutor update` uninstall the old uv tool before installing, since both provide `tutor`. |
| `workspace.py` | `create` / `sync_managed` / `import_legacy`. Sync always overwrites `.claude/skills`, `settings.json`, `maps/default`, `maps/books` and `database/`. It replaces `CLAUDE.md` only if the user hasn't edited it; otherwise it writes `CLAUDE.md.new`. `template_hash()` triggers a sync on start whenever the template changes. |
| `tutorassist/web/` | Vanilla JS with no build step. The desk has a selected student (`S.focus`, kept in localStorage): it shows that student's session tiles and an inline viewer (PDF / source / download), filters the conversations, and sends `student` + `date` with chat messages, which the server turns into a bracketed context line for the agent. In `app.js`, use `fill(el, …)` rather than `replaceChildren` (`fill` drops null children). `app.css` defines its color and motion tokens at the top and has dark mode. Keep copy short: one line of help at most, secondary actions go in a ⋯ menu (`menuButton`), icons come from `icon()`. Motion answers the tutor's own clicks (the nav highlighter in `moveNavHl`, tiles fanning in once per student, menus, dialogs) and stops under `prefers-reduced-motion`. The map checklist must never move under the tutor: ticks go through `saveCovered()` (shown at once, saved one after another), every repaint through `keepPlace()`, which units are open lives in `S.smapOpen`, and `refreshStudents()` rebuilds the Students page only when something other than the ticks changed. The Questions tab shows only while there are open questions. Document chips are green when the PDF exists (`.tile.made`), gray and dashed when not. The viewer's full screen is CSS only (`.viewer.full`, `setFull()`), so the PDF isn't reloaded; its prompt box sends through `sendChat()` like the composer and `paintPeek()` mirrors that run in the reply window. Chat messages carry the open document as `document`; the server names it in the context line only if it's a real session file. `reloadIfChanged()` refreshes the open document when a run lists it in `files`. Hiding the header or desk sidebar (`S.layout`, localStorage `ta.layout`) leaves a pull tab on that edge. `vendor/` holds marked and DOMPurify. |
| `tutorassist/template/` | `agent-spec.md`; the seed `roster.json`, `books.json` and `open-questions.md`; `sample.json` (the example students Test Student 1 and 2 plus the two book keys they cite, added only to brand-new workspaces by `tutor setup` / `init` / `serve`; `workspace.only_sample_students()` keeps them from blocking an import); `claude_dir/`, which becomes the workspace's `.claude/` (`settings.json` plus `skills/`; it's named without a dot so packaging keeps it); `maps/`; and `database/`, the lesson database (599 Worksheet Studio lessons, one per default-map topic, named by topic ID, plus each map's `book.json` table of contents), installed as the workspace's `database/`. |
| `scripts/database/` | How the lessons are written and checked: `AUTHORING.md` (the lesson skeleton and rules), `tools/` (`booktool.py` reads the maps, the College Board lists in `tools/ced/` and the textbooks' extracted text from `BOOKTEXT`; `lint_lessons.py`, `relint_all.sh`, `audit.py` → `COVERAGE.md`, `init_book.py` → `book.json`, `build_book.py` → one PDF per book in `_build/`), `verification/<ID>_check.py` (one sympy/numpy script per lesson; `check_all.py` runs them all from the repo root), and the AP Physics 1 study-guide sources. |

## Dev loop

```bash
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest                      # tests/fake_claude.py stands in for the CLI: no network, no usage
TUTORASSIST_HOME=/tmp/ta-dev TUTOR_CLAUDE_BIN=$PWD/tests/fake_claude.py \
  .venv/bin/tutor serve --workspace /tmp/ta-ws --port 8788 --no-browser   # sandbox UI with a fake agent
# add ANTHROPIC_BASE_URL=http://127.0.0.1:9 (and unset any HTTPS_PROXY) to see it offline
tutor update                          # reinstall the real app from this folder and restart it
```

After changing how messages about documents are read, replay a few dozen real phrasings and look at
every reading: a wrong action is worse than one left to Claude. After changing `grading.py`, mark every
lesson problem's own answer (`tests/test_grading.py` does a sample): none may come back wrong.

The background app's log is at `~/.tutorassist/server.log`. A real agent run uses the
user's Claude plan, so test with the fake CLI unless the change needs the real one.

## Gotchas

- Packaging is **hatchling**, and everything under `tutorassist/` ships. Don't go back to
  setuptools: its in-tree `build/` folder shipped stale files on reinstall.
- Installs and updates use `uv tool install --force --reinstall`, so there's no need to
  bump the version for an update to take effect.
- The agent can't answer prompts mid-run, so anything needing approval is simply denied.
  The agent's shell rules live in `agent-spec.md` → "Running inside TutorAssist". If you change `engine.SHELL_COMMANDS`, keep that section in step with it.
- The skills in `template/claude_dir/skills/` are adapted copies of the claude.ai skills;
  `worksheet-studio-pdf` keeps only its format docs and examples (plus
  `scripts/skill_extras/`'s `guided_template.txt`), because the generator lives in
  `tutorassist/studio/`. Re-vendor everything with
  `python3 scripts/vendor_skills.py /path/to/skills` (its patches are asserted). They expect
  the version of `worksheet-studio-pdf` with `[diagram]`, `[solid]` and `[graph3d]`; an older
  copy of the skill fails the patches instead of silently dropping those features. One
  generator patch fixes a real bug in the original: a problem with a graph or table was an
  unbreakable minipage, so one taller than a page lost its tail (a guided worksheet's
  practice part vanished). It's now measured first and flows when too tall; keep that
  patch when re-vendoring.
- 3-D pictures cost TeX time per path, so `figures3d.py` keeps them small: fills come
  from a thinned grid (`max_cells`), and a see-through solid's faces are depth-banded and
  merged into one path per color, all wound the same way so overlapping faces never cancel.
  Hidden-line tests still use the full grid. A page of six solids builds in about 2.5 s per
  pdflatex pass; watch that number if you add detail.
- The lesson database is product content, like the maps. Change a lesson in
  `tutorassist/template/database/`, then run `python3 scripts/database/check_all.py <ID>`,
  `python3 scripts/database/tools/lint_lessons.py --compile <file>` and
  `python3 scripts/database/tools/audit.py` (all three must stay clean). A new default-map
  topic needs its lesson, `book.json` entry (`init_book.py`) and check script:
  `tests/test_maps.py` fails when a topic has no lesson. Lessons are original writing that
  cites textbook sections; never commit textbook text, the `BOOKTEXT` extracts, or the
  `_build/` PDFs.
- The generator also draws `[diagram]` (physics), `[solid]` (3-D solids, nets), `[graph3d]`
  (surfaces, vectors, solids of revolution, cross sections: the lessons' notation), calculus `[graph]` items
  (`shade`, `riemann`, `slopefield`, `parametric`, `polar`, `implicit`, `tangent`, `secant`)
  and `[figure]` number lines; `[settings keep: off, nameline: off]` makes a document flow
  like a book (lessons). Defaults are unchanged, so session worksheets build as before.
- The agent must never compile or look at pages; the build report is its only view. If
  you add a check that needs the pages, put it in `studio/build.py:_inspect` so the report
  carries it.
- The app was called "Tutoring Agent" until v0.2. The old names survive only in
  `migrate.py`, `install.sh`'s uninstall line, and `config.app_home()` (which still honors
  `TUTOR_AGENT_HOME`). The `tutor` command and the `TUTOR_*` variables kept their names.
- This folder is published as a public repo. Never commit real student names, a tutor's
  roster, calendar links or textbook PDFs; tests and examples use Test Student 1 / 2 and
  made-up names. `docs/` holds the README screenshots (taken from a demo workspace).
- Never handle Claude credentials in the app; authentication belongs entirely to the
  `claude` CLI (Anthropic's terms). `ANTHROPIC_API_KEY` passes through via the
  environment.
