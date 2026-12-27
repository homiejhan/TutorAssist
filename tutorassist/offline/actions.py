"""Carrying out actions, and saying what was done.

Everything a message changes is worked out on a copy of the roster and saved once, with a
record of the students before and after so it can be undone. Reads never write.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .. import calendar_ics, documents, maps, roster
from ..config import write_json_atomic
from ..studio import build
from . import grading
from .makers import PaperWork
from .model import ModelError
from .topics import Finder, Unknown

QUEUE_SIZE = 4  # how many topics a refilled Cover next session holds
SHOW = 8        # topics listed before "and N more"

HELP = """**What I can do on this computer, without Claude**
- **Worksheets:** "prep today", "make a 20-question homework on slope", "replace question 3 with an easier one", "make the eval shorter"
- **Grading:** "she missed 4 and 7 on the eval", or type the answers under **Log feedback**
- **Progress:** "check off these", "we only covered the first two", "check off everything before fluids", "how far along is she?"
- **Next session:** "what's next?", "next session do partial fractions", "save the rest for next session"
- **Lessons:** "show the lesson on the unit circle", "lessons for what's next"
- **Schedule:** "who do I have tomorrow?", "add a session with Ana Tuesday 4–5:30"
- **Notes:** "add a weakness: drops negative signs", "what are her weaknesses?"
- **Look back:** "what did we cover last session?", "show last week's homework"
- **Undo:** "undo"

Worksheets, evals and homework come from the lesson database, so every answer has been checked."""


@dataclass
class Reply:
    text: str
    needs_claude: bool = False      # part of the message (or all of it) is left for Claude
    choices: list[str] = field(default_factory=list)  # answers to offer when the reply is a question
    pending: dict | None = None     # what the next message may answer
    undo: dict | None = None        # how to take the changes back
    files: list[str] = field(default_factory=list)    # session PDFs to show
    schedule_changed: bool = False
    undone: str | None = None       # the run whose changes this message took back
    answered: bool = False          # this message answered the question about an earlier one
    stopped: bool = False           # the tutor pressed Stop


# --------------------------------------------------------------------------- undo
def undo_path(ws: Path, run_id: str) -> Path:
    return ws / ".tutor" / "undo" / f"{re.sub(r'[^0-9A-Za-z_-]', '', run_id)}.json"


def save_undo(ws: Path, run_id: str, rec: dict) -> None:
    write_json_atomic(undo_path(ws, run_id), rec)
    old = sorted(undo_path(ws, "x").parent.glob("*.json"), key=lambda p: p.stat().st_mtime)
    for p in old[:-50]:
        p.unlink(missing_ok=True)


def latest_undo(ws: Path) -> str | None:
    d = undo_path(ws, "x").parent
    files = sorted(d.glob("*.json"), key=lambda p: p.stat().st_mtime) if d.is_dir() else []
    return files[-1].stem if files else None


class CantUndo(RuntimeError):
    pass


def undo(ws: Path, run_id: str) -> str:
    """Take one run's changes back. Only when nobody has changed those students since."""
    p = undo_path(ws, run_id)
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        raise CantUndo("There's nothing to undo.") from None
    data = roster.load(ws)
    now = {s.get("name"): i for i, s in enumerate(data["students"])}
    for rel, text in (rec.get("filesAfter") or {}).items():
        f = ws / rel
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            raise CantUndo(f"{f.stem.replace('_', ' ')} has changed since then, so I left everything alone.")
    for name, after in (rec.get("after") or {}).items():
        if name not in now or data["students"][now[name]] != after:
            raise CantUndo(f"{name}'s record has changed since then, so I left it alone. You can fix it on the Students page.")
    for name, before in (rec.get("before") or {}).items():
        data["students"][now[name]] = before
    if rec.get("before"):
        roster.save(ws, data)
    for rel, old in (rec.get("files") or {}).items():
        f = ws / rel
        if old is None:
            for out in build.output_paths(ws, f):
                out.unlink(missing_ok=True)
            f.unlink(missing_ok=True)
        else:
            f.write_text(old, encoding="utf-8")
            build.build_source(ws, f)
    items = calendar_ics.load_manual(ws)
    if rec.get("added"):
        items = [i for i in items if i.get("id") not in rec["added"]]
    items += [i for i in rec.get("removed") or [] if i.get("id") not in {x.get("id") for x in items}]
    if rec.get("added") or rec.get("removed"):
        calendar_ics.save_manual(ws, items)
    p.unlink(missing_ok=True)
    who = ", ".join(rec.get("before") or {})
    if not who and rec.get("files"):
        return "Undone. The documents are back to how they were."
    return "Undone." + (f" {who} {'is' if ',' not in who else 'are'} back to how it was." if who else "")


# --------------------------------------------------------------------------- small formatting
def day_label(d: dt.date, today: dt.date) -> str:
    n = (d - today).days
    if n in (0, 1, -1):
        return {0: "Today", 1: "Tomorrow", -1: "Yesterday"}[n]
    return f"{d:%a, %b} {d.day}"


def day_phrase(d: dt.date, today: dt.date) -> str:
    """The same day inside a sentence: "today", "on Tue, Oct 20"."""
    w = day_label(d, today)
    return w.lower() if w in ("Today", "Tomorrow", "Yesterday") else "on " + w


def clock(minutes: int) -> str:
    h, m = divmod(minutes, 60)
    return f"{h % 12 or 12}:{m:02d} {'AM' if h % 24 < 12 else 'PM'}"


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


# --------------------------------------------------------------------------- doing
class Doer:
    def __init__(self, ctx, cat, data: dict):
        self.ctx, self.cat = ctx, cat
        self.data = copy.deepcopy(data)
        self.before = {s.get("name"): copy.deepcopy(s) for s in data.get("students", [])}
        self.today = ctx.now.date()
        self.out: list[str] = []
        self.left: list[dict] = []      # clauses for Claude
        self.files: list[str] = []
        self.added: list[str] = []
        self.removed: list[dict] = []
        self.refill: dict[tuple, dict] = {}  # (student, subject) → topics not to refill with
        self.queue_said: set[tuple] = set()
        self.papers = PaperWork(ctx, cat, self)
        self.needs_claude = False
        self.pending_undo: str | None = None
        self.undone: str | None = None

    # ------------------------------------------------------------------ helpers
    def phrase(self, day: str) -> str:
        return day_phrase(dt.date.fromisoformat(day), self.today)

    def do_paper(self, a: dict) -> None:
        self.papers.do(a)

    def do_write(self, a: dict) -> None:
        from . import local
        m = self.ctx.model() if self.ctx.model else None
        if not m:
            self.left.append({"text": a["text"], "why": ""})
            return
        self.ctx.say("Writing…")
        try:
            self.out.append(local.write(self.ctx, self.cat, self.student(a["student"]), a["text"], m) + "\n\n*Written by the local model, so check it before you use it.*")
        except ModelError as e:
            self.out.append(str(e))

    def do_grade(self, a: dict) -> None:
        grading.log(self, a)

    def student(self, name: str) -> dict:
        return next(s for s in self.data["students"] if s.get("name", "").strip().lower() == name.strip().lower())

    def topic(self, tid: str, lesson: bool = True) -> str:
        t = self.cat.topics.get(tid)
        s = f"{tid} {t.title}" if t else tid
        if lesson and maps.lesson_for(self.ctx.ws, tid):
            s += f" · [Lesson](/api/lessons/{tid}/pdf)"
        return s

    def by_unit(self, ids: list[str], s: dict) -> str:
        """A long list as counts per unit: 'Polynomial Functions: all 9'."""
        left, rows = set(ids), []
        mids = list(dict.fromkeys([*maps.maps_for_student(self.cat, s), *(self.cat.topics[t].home for t in ids if t in self.cat.topics)]))
        for m in mids:
            for u in self.cat.maps[m].units if m in self.cat.maps else []:
                hit = [t for t in u["topics"] if t in left]
                if hit:
                    left -= set(hit)
                    rows.append(f"- {u['title']}: " + (f"all {len(hit)}" if len(hit) == len(u["topics"]) else f"{len(hit)} of {len(u['topics'])}"))
        return "\n".join(rows)

    def listing(self, ids: list[str], *, numbered: bool = False, lesson: bool = False, limit: int = SHOW) -> str:
        rows = [f"{i}. " + self.topic(t, lesson) if numbered else "- " + self.topic(t, lesson) for i, t in enumerate(ids[:limit], 1)]
        if len(ids) > limit:
            rows.append(f"\n…and {len(ids) - limit} more" if numbered else f"- …and {len(ids) - limit} more")
        return "\n".join(rows)

    def entry(self, s: dict, subject: str | None, ids: list[str] | None = None) -> dict:
        """The dict holding coverNextSession for one of the student's subjects."""
        if not s.get("subjects"):
            return s
        if subject:
            for e in s["subjects"]:
                if e["subject"].lower() == subject.lower():
                    return e
        if ids:  # the subject whose maps teach these topics
            for e in s["subjects"]:
                on = {t for m in maps.maps_for_subject(self.cat, {**e, "maps": e.get("maps") or []}) for t in self.cat.maps[m].topic_ids()}
                if any(t in on for t in ids):
                    return e
        return s["subjects"][0]

    def _entry_maps(self, e: dict) -> list[str]:
        return maps.maps_for_subject(self.cat, {"subject": e.get("subject", ""), "maps": e.get("maps") or []})

    def ids_of(self, line: str) -> list[str]:
        return maps.resolve(self.cat, line)

    def line(self, s: dict, tid: str) -> str:
        book = (s.get("textbook") or "").split()
        return maps.entry_for(self.cat, tid, book[0] if book else None)

    def fill(self, s: dict, e: dict, n: int, skip: set[str]) -> None:
        """Top the queue up to n with the first uncovered topics on this subject's maps."""
        covered = set(s.get("covered") or [])
        q = e.setdefault("coverNextSession", [])
        have = {t for ln in q for t in self.ids_of(ln)}
        for m in self._entry_maps(e):
            for t in self.cat.maps[m].topic_ids():
                if len(q) >= n:
                    return
                if t in self.cat.topics and t not in covered and t not in have and t not in skip:
                    q.append(self.line(s, t))
                    have.add(t)

    def say_queue(self, s: dict, e: dict, title: str = "Next session") -> None:
        key = (s["name"], e.get("subject", ""))
        self.queue_said.add(key)
        ids = [(self.ids_of(ln) or [None])[0] for ln in e.get("coverNextSession") or []]
        rows = [f"{i}. " + (self.topic(t) if t else ln) for i, (t, ln) in enumerate(zip(ids, e.get("coverNextSession") or []), 1)]
        who = f"{s['name']}" + (f" ({e['subject']})" if s.get("subjects") else "")
        self.out.append(f"**{title}: {who}**\n" + ("\n".join(rows) if rows else "Nothing queued."))

    # ------------------------------------------------------------------ run
    def run(self, actions: list[dict]) -> Reply:
        for a in actions:
            op = a["op"]
            if op == "claude":
                self.left.append(a)
                continue
            try:
                getattr(self, "do_" + op)(a)
            except Unknown as e:
                self.out.append(f"I couldn't find {e}.")
            if self.ctx.stopped():
                break
        self._refills()
        self.papers.flush()
        if self.ctx.stopped():  # the roster stays as it was; documents finished by then are kept (and can be undone)
            self.data = {**self.data, "students": [copy.deepcopy(self.before[s["name"]]) for s in self.data["students"]]}
            self.left, self.needs_claude = [], False
            self.out = ["Stopped." + (f" Finished before that: {plural(len(self.papers.files), 'PDF')}." if self.papers.files else " Nothing was changed.")]
        self.files += [f for f in self.papers.files if f not in self.files]
        if self.pending_undo:
            return Reply(self.pending_undo, undone=self.undone, schedule_changed=bool(self.undone))
        changed = [s["name"] for s in self.data["students"] if s != self.before.get(s["name"])]
        rec = None
        docs = self.papers.before
        if changed or self.added or self.removed or docs:
            if changed:
                roster.save(self.ctx.ws, self.data, self.today)
            saved = {s["name"]: s for s in roster.load(self.ctx.ws)["students"]}
            rec = {"before": {n: self.before[n] for n in changed}, "after": {n: saved[n] for n in changed},
                   "added": self.added, "removed": self.removed, "files": docs,
                   "filesAfter": {f: (self.ctx.ws / f).read_text(encoding="utf-8") for f in docs}}
        text = "\n\n".join(x for x in self.out if x)
        if self.left:
            text = (text + "\n\n" if text else "") + self._leftover()
        return Reply(text or "Nothing to change.", needs_claude=bool(self.left) or self.needs_claude, undo=rec, files=self.files, stopped=self.ctx.stopped(),
                     schedule_changed=bool(self.added or self.removed))

    def _leftover(self) -> str:
        bits = "; ".join(f"“{a['text']}”" for a in self.left)
        whys = [a["why"] for a in self.left if a.get("why")]
        if self.out:
            return f"**Left for Claude:** {bits}" + (f" ({'; '.join(whys)})" if whys else "")
        if len(self.left) > 1 and whys:
            return f"I can't do these without Claude: {bits} ({'; '.join(whys)}). Type **help** to see what works offline."
        first = "I can't do that one without Claude." if not whys else f"I couldn't work that out: {'; '.join(whys)}."
        return first + " Type **help** to see what works offline."

    def _refills(self) -> None:
        for (name, subject), opt in self.refill.items():
            s = self.student(name)
            e = self.entry(s, subject)
            self.fill(s, e, opt["n"], opt["skip"])
        for name, subject in self.refill:
            s = self.student(name)
            e = self.entry(s, subject)
            if (name, e.get("subject", "")) not in self.queue_said:
                self.say_queue(s, e)

    def _want_refill(self, s: dict, e: dict, n: int = QUEUE_SIZE, skip: set[str] | None = None) -> None:
        k = (s["name"], e.get("subject") if s.get("subjects") else None)
        o = self.refill.setdefault(k, {"n": n, "skip": set()})
        o["n"] = max(o["n"], n) if n == QUEUE_SIZE else n
        o["skip"] |= skip or set()

    # ------------------------------------------------------------------ writes
    def do_cover(self, a: dict) -> None:
        s = self.student(a["student"])
        if not a["ids"]:
            self.out.append("OK, left as it was.")
            return
        have = list(s.get("covered") or [])
        new = [t for t in dict.fromkeys(a["ids"]) if t not in have]
        old = [t for t in dict.fromkeys(a["ids"]) if t in have]
        if new:
            s["covered"] = have + new
            day = day_phrase(dt.date.fromisoformat(a["sheet"]), self.today) if a.get("sheet") else ""
            src = "" if not day else f", from the {day[3:]} worksheet" if day.startswith("on ") else f", from {day}'s worksheet"
            self.out.append(f"**Checked off for {s['name']}** ({len(new)}{src})\n" + (self.listing(new) if len(new) <= SHOW else self.by_unit(new, s)))
        elif old:
            names = ", ".join(self.cat.topics[t].title for t in old[:4]) + (f" and {len(old) - 4} more" if len(old) > 4 else "")
            self.out.append(f"Already checked off for {s['name']}: {names}.")
        done = set(a["ids"])
        for e in s.get("subjects") or [s]:
            q = e.get("coverNextSession") or []
            keep = [ln for ln in q if not (self.ids_of(ln) and set(self.ids_of(ln)) <= done)]
            on = {t for m in self._entry_maps(e) for t in self.cat.maps[m].topic_ids()}
            if len(keep) != len(q) or (new and not q and done & on):
                e["coverNextSession"] = keep
                self._want_refill(s, e)

    def do_uncover(self, a: dict) -> None:
        s = self.student(a["student"])
        gone = [t for t in s.get("covered") or [] if t in set(a["ids"])]
        if not gone:
            self.out.append(f"Those weren't checked off for {s['name']}.")
            return
        s["covered"] = [t for t in s["covered"] if t not in gone]
        if not s["covered"]:
            s.pop("covered")
        self.out.append(f"**Unchecked for {s['name']}** ({len(gone)})\n" + (self.listing(gone) if len(gone) <= SHOW else self.by_unit(gone, s)))

    def do_keep(self, a: dict) -> None:
        """Topics that weren't reached: they stay (or go back) at the front of the queue."""
        s = self.student(a["student"])
        e = self.entry(s, a.get("subject"), a["ids"])
        ticked = [t for t in a["ids"] if t in set(s.get("covered") or [])]
        ids = [t for t in a["ids"] if t not in ticked]
        if ids:
            self._front(s, e, ids)
            self._want_refill(s, e)
        if ticked:
            self.out.append("Still checked off from before: " + ", ".join(self.cat.topics[t].title for t in ticked[:5]) +
                            (f" and {len(ticked) - 5} more" if len(ticked) > 5 else "") + ". Say “uncheck …” to change that.")

    def _front(self, s: dict, e: dict, ids: list[str]) -> None:
        q = e.get("coverNextSession") or []
        rest = [ln for ln in q if not set(self.ids_of(ln)) & set(ids)]
        e["coverNextSession"] = [self.line(s, t) for t in ids] + rest

    def do_queue(self, a: dict) -> None:
        s = self.student(a["student"])
        ids = list(dict.fromkeys(a["ids"]))
        e = self.entry(s, a.get("subject"), ids)
        covered = set(s.get("covered") or [])
        if a["mode"] == "fill":
            for x in ([e] if a.get("subject") or not s.get("subjects") else s["subjects"]):
                x["coverNextSession"] = [ln for ln in x.get("coverNextSession") or [] if not (self.ids_of(ln) and set(self.ids_of(ln)) <= covered)]
                if a.get("n") and a["n"] != QUEUE_SIZE:
                    x["coverNextSession"] = x["coverNextSession"][: a["n"]]
                self._want_refill(s, x, a.get("n") or QUEUE_SIZE)
            return
        if len(ids) > 6:  # a whole unit: start with what hasn't been taught
            fresh = [t for t in ids if t not in covered] or ids
            self.out.append(f"That's {len(ids)} topics, so I queued the first {QUEUE_SIZE} not covered yet." if fresh != ids or len(ids) > QUEUE_SIZE else "")
            ids = fresh[:QUEUE_SIZE]
        if a["mode"] == "only":
            e["coverNextSession"] = [self.line(s, t) for t in ids]
        elif a["mode"] == "append":
            have = {t for ln in e.get("coverNextSession") or [] for t in self.ids_of(ln)}
            e["coverNextSession"] = list(e.get("coverNextSession") or []) + [self.line(s, t) for t in ids if t not in have]
        else:
            self._front(s, e, ids)
            e["coverNextSession"] = e["coverNextSession"][: max(len(ids), 5)]
        self.refill.pop((s["name"], e.get("subject") if s.get("subjects") else None), None)
        self.say_queue(s, e)

    def do_unqueue(self, a: dict) -> None:
        s = self.student(a["student"])
        hit = []
        for e in s.get("subjects") or [s]:
            q = e.get("coverNextSession") or []
            keep = [ln for ln in q if not set(self.ids_of(ln)) & set(a["ids"])]
            if len(keep) != len(q):
                hit += [t for ln in q if ln not in keep for t in self.ids_of(ln)]
                e["coverNextSession"] = keep
                self._want_refill(s, e, skip=set(a["ids"]))
        if hit:
            self.out.append(f"**Taken off {s['name']}'s next session:** " + ", ".join(self.cat.topics[t].title for t in hit if t in self.cat.topics) +
                            ". It isn't checked off, so it can come up again. Say “check it off” to drop it for good.")
        else:
            self.out.append(f"That isn't queued for {s['name']}.")

    def do_note(self, a: dict) -> None:
        s = self.student(a["student"])
        lines = s.setdefault(a["field"], [])
        if any(x.strip().lower().rstrip(".") == a["text"].strip().lower().rstrip(".") for x in lines):
            self.out.append(f"That's already in {s['name']}'s {a['field']}.")
            return
        lines.append(a["text"])
        self.out.append(f"**Added to {s['name']}'s {a['field']}:** {a['text']}")

    def do_status(self, a: dict) -> None:
        s = self.student(a["student"])
        s["status"] = a["value"]
        self.out.append(f"{s['name']} is now {a['value']}.")

    def do_hw(self, a: dict) -> None:
        s = self.student(a["student"])
        s["hw"] = a["value"]
        self.out.append(f"Homework is now {'on' if a['value'] else 'off'} for {s['name']}.")

    def do_subject(self, a: dict) -> None:
        s = self.student(a["student"])
        if s.get("subjects"):
            self.out.append(f"{s['name']} has several subjects. Change them on the **Students** page.")
            return
        was = s.get("subject", "")
        if was == a["value"]:
            self.out.append(f"{s['name']}'s subject is already {was}.")
            return
        s["subject"] = a["value"]
        s.pop("maps", None)
        on = {t for m in self._entry_maps(s) for t in self.cat.maps[m].topic_ids()}
        s["coverNextSession"] = [ln for ln in s.get("coverNextSession") or [] if set(self.ids_of(ln)) & on]
        self.out.append(f"**{s['name']}'s subject:** {was or '(none)'} → {a['value']}")
        self._want_refill(s, s)

    def do_add_session(self, a: dict) -> None:
        d = dt.date.fromisoformat(a["date"])
        hm = lambda m: f"{m // 60:02d}:{m % 60:02d}"  # noqa: E731
        s = self.student(a["student"])
        sub = [a["subject"]] if a.get("subject") and s.get("subjects") else None
        item = calendar_ics.add_manual(self.ctx.ws, s["name"], a["date"], hm(a["start"]), hm(a["end"]), sub)
        self.added.append(item["id"])
        why = [] if a["dated"] else ["you didn't say a day"]
        why += ["an hour, since you didn't say how long"] if a["assumed"] else []
        self.out.append(f"**Session added:** {s['name']}, {day_phrase(d, self.today)} {clock(a['start'])}–{clock(a['end'])}" +
                        (f" ({'; '.join(why)})" if why else "") + ". It's in TutorAssist only, not on your calendar.")

    def do_remove_session(self, a: dict) -> None:
        tz = self.ctx.now.tzinfo
        s = self.student(a["student"])
        evs = [e for e in calendar_ics.load_schedule(self.ctx.ws).get("events", []) if (e.get("student") or "").lower() == s["name"].lower()
               and (not a["date"] or calendar_ics.event_start(e, tz).date().isoformat() == a["date"])]
        evs.sort(key=lambda e: calendar_ics.event_start(e, tz))
        mine = [e for e in evs if e.get("source") == "manual"]
        if mine:
            mid = mine[0]["id"].split(":", 1)[1]
            items = calendar_ics.load_manual(self.ctx.ws)
            self.removed += [i for i in items if i.get("id") == mid]
            calendar_ics.remove_manual(self.ctx.ws, mid)
            st = calendar_ics.event_start(mine[0], tz)
            self.out.append(f"**Session removed:** {s['name']}, {day_phrase(st.date(), self.today)} {clock(st.hour * 60 + st.minute)}.")
        elif evs:
            self.out.append(f"{s['name']}'s session is on your calendar, so cancel it there. TutorAssist only reads the calendar.")
        else:
            self.out.append(f"I don't see a session for {s['name']}" + (f" {day_phrase(dt.date.fromisoformat(a['date']), self.today)}." if a["date"] else "."))

    def do_undo(self, a: dict) -> None:
        rid = latest_undo(self.ctx.ws)
        if not rid:
            self.pending_undo = "There's nothing to undo."
            return
        try:
            self.pending_undo = undo(self.ctx.ws, rid)
            self.undone = rid
        except CantUndo as e:
            self.pending_undo = str(e)

    # ------------------------------------------------------------------ reads
    def do_say(self, a: dict) -> None:
        self.out.append(a["text"])

    def do_help(self, a: dict) -> None:
        self.out.append(HELP)

    def _subjects(self, s: dict, subject: str | None) -> list[dict]:
        es = s.get("subjects") or [s]
        return [e for e in es if e.get("subject", "").lower() == subject.lower()] or es if subject else es

    def do_next(self, a: dict) -> None:
        s = self.student(a["student"])
        for e in self._subjects(s, a.get("subject")):
            view = {**e, "coverNextSession": list(e.get("coverNextSession") or [])}
            covered = set(s.get("covered") or [])
            view["coverNextSession"] = [ln for ln in view["coverNextSession"]][: max(a["n"], QUEUE_SIZE)]
            queued = len(view["coverNextSession"])
            self.fill({**s, "covered": sorted(covered)}, view, a["n"], set())
            self.say_queue(s, view, "Next up")
            if queued == 0 and view["coverNextSession"]:
                self.out[-1] += "\n\nNothing is queued, so this is the map's order."

    def do_progress(self, a: dict) -> None:
        s = self.student(a["student"])
        subject = a.get("subject")
        mids = [a["map"]] if a.get("map") else list(dict.fromkeys(m for e in self._subjects(s, subject) for m in self._entry_maps(e)))
        if not mids:
            self.out.append(f"{s['name']} has no subject map yet. Pick one on the **Students** page.")
            return
        for p in [p for m in mids for p in maps.progress(self.cat, s, m)]:
            pct = round(100 * p["done"] / p["total"]) if p["total"] else 0
            head = f"**{s['name']}: {p['name']}** {p['done']} of {p['total']} topics covered ({pct}%)"
            if p["done"] == p["total"]:
                self.out.append(head + ". Everything is covered.")
                continue
            rows = []
            for u in p["units"]:
                left = u["total"] - u["done"]
                if a["show"] == "done" and u["done"]:
                    rows.append(f"- {u['title']}: {u['done']} of {u['total']}")
                elif a["show"] != "done" and left:
                    names = [t["title"] for t in u["topics"] if not t["covered"]]
                    rows.append(f"- {u['title']}: {left} left" + (f" ({', '.join(names)})" if left <= 3 and len(rows) < 12 else ""))
            title = "Covered so far" if a["show"] == "done" else "Still to cover"
            self.out.append(head + (f"\n\n{title}:\n" + "\n".join(rows) if rows else ""))

    def do_is_covered(self, a: dict) -> None:
        s = self.student(a["student"])
        cov = set(s.get("covered") or [])
        yes, no = [t for t in a["ids"] if t in cov], [t for t in a["ids"] if t not in cov]
        if not no:
            self.out.append(f"Yes. {s['name']} has covered " + ", ".join(self.cat.topics[t].title for t in yes[:6]) + (f" and {len(yes) - 6} more" if len(yes) > 6 else "") + ".")
        elif not yes:
            self.out.append(f"Not yet for {s['name']}:\n{self.listing(no, lesson=True)}")
        else:
            self.out.append(f"Partly. {s['name']} has covered {len(yes)} of {len(a['ids'])}. Still to go:\n{self.listing(no, lesson=True)}")

    def do_covered_on(self, a: dict) -> None:
        s = self.student(a["student"])
        f = Finder(self.cat, s, self.ctx.ws)
        dates = f.sheet_dates()
        if a["date"] == "last":
            past = [d for d in dates if d <= self.today.isoformat()]
            day = past[0] if past else None
        else:  # the nearest worksheet within three days ("two weeks ago" is rarely exact)
            want = dt.date.fromisoformat(a["date"])
            near = sorted(dates, key=lambda d: abs((dt.date.fromisoformat(d) - want).days))
            day = near[0] if near and abs((dt.date.fromisoformat(near[0]) - want).days) <= 3 else None
        sh = f.sheet(day) if day else None
        if not sh:
            self.out.append(f"I don't have a worksheet for {s['name']} from then.")
            return
        cov = set(s.get("covered") or [])
        rows = []
        for n, head, ids in sh.items:
            mark = " ✓" if ids and set(ids) <= cov else ""
            rows.append(f"{n}. {head}{mark}")
        self.out.append(f"**{s['name']}'s worksheet {day_phrase(dt.date.fromisoformat(day), self.today)}**\n" + "\n".join(rows) +
                        "\n\n✓ = checked off now. I keep no notes on what was actually reached that day.")

    def do_card(self, a: dict) -> None:
        s = self.student(a["student"])
        bits = [f"**{s['name']}** · {maps.subject_label(s) or 'no subject'} · homework {'on' if s.get('hw') else 'off'}" + (" · paused" if s.get("status") == "paused" else "")]
        for f, t in (("strengths", "Strengths"), ("weaknesses", "Weaknesses")):
            bits.append(f"**{t}**\n" + ("\n".join(f"- {x}" for x in s.get(f) or []) or "None noted."))
        self.out.append("\n\n".join(bits))

    def do_find(self, a: dict) -> None:
        s = self.student(a["student"]) if a.get("student") else {"name": "", "subject": "", "coverNextSession": []}
        f = Finder(self.cat, s, self.ctx.ws)
        r = f.rank(a["text"], None if f.pool else list(self.cat.topics))[:6]
        if not r and f.pool:
            r = f.rank(a["text"], list(self.cat.topics))[:6]
        self.out.append(f"**Topics about “{a['text']}”**\n" + "\n".join("- " + self.topic(t) for _, _, t in r) if r else f"No topic matches “{a['text']}”.")

    def do_lesson(self, a: dict) -> None:
        ids = a["ids"]
        if a["what"] == "next":
            s = self.student(a["student"])
            ids = []
            for e in s.get("subjects") or [s]:
                q = [t for ln in e.get("coverNextSession") or [] for t in self.ids_of(ln)[:1]]
                ids += q or maps.next_topics(self.cat, s, QUEUE_SIZE, subject=e.get("subject") if s.get("subjects") else None)
        ids = [t for t in ids if maps.lesson_for(self.ctx.ws, t)]
        if not ids:
            self.out.append("There's no lesson for that.")
            return
        head = f"**Lessons for {a['student']}'s next session**" if a["what"] == "next" else "**Lesson**" if len(ids) == 1 else f"**Lessons** ({len(ids)})"
        self.out.append(head + "\n" + self.listing(ids, lesson=True, limit=12))

    def do_docs(self, a: dict) -> None:
        s = self.student(a["student"])
        root = self.ctx.ws / "material"
        dates = sorted((p.name for p in root.iterdir() if p.is_dir() and documents.DATE_RE.match(p.name)), reverse=True) if root.is_dir() else []
        if a["date"]:
            want = dt.date.fromisoformat(a["date"])
            dates = sorted((d for d in dates if abs((dt.date.fromisoformat(d) - want).days) <= 3), key=lambda d: abs((dt.date.fromisoformat(d) - want).days))
        for d in dates:
            hits = [f"material/{d}/{s['name']}_{d}_{t}.pdf" for t in a["types"] if (root / d / f"{s['name']}_{d}_{t}.pdf").exists()]
            if hits:
                self.files += hits
                self.out.append(f"{s['name']}'s documents {day_phrase(dt.date.fromisoformat(d), self.today)}:")
                return
        self.out.append(f"I don't have that for {s['name']}.")

    def do_schedule(self, a: dict) -> None:
        tz = self.ctx.now.tzinfo
        sched = calendar_ics.load_schedule(self.ctx.ws)
        start = dt.date.fromisoformat(a["date"])
        evs = sorted(sched.get("events", []), key=lambda e: calendar_ics.event_start(e, tz))
        if a.get("student"):
            evs = [e for e in evs if (e.get("student") or "").lower() == a["student"].lower()]
        now = self.ctx.now
        if a["span"] == "next":
            evs = [e for e in evs if calendar_ics.event_start(e, tz) >= now][:1 if a.get("student") else 1]
        elif a["span"] == "day":
            evs = [e for e in evs if calendar_ics.event_start(e, tz).date() == start]
        rows: list[str] = []
        last = None
        for e in evs:
            st = calendar_ics.event_start(e, tz)
            label = day_label(st.date(), self.today)
            mins = calendar_ics.event_minutes(e)
            when = clock(st.hour * 60 + st.minute) if "dateTime" in e["start"] else "all day"
            subj = " + ".join(e.get("subjects") or [])
            row = f"- {when}: {e.get('student') or e['summary']}" + (f", {mins} min" if mins else "") + (f" ({subj})" if subj else "")
            if label != last:
                rows.append(f"{chr(10) if rows else ''}**{label}**\n")
                last = label
            rows.append(row)
        text = "\n".join(rows).replace("**\n\n-", "**\n-")
        if not rows:
            who = f" with {a['student']}" if a.get("student") else ""
            text = f"No sessions{who} " + ("coming up in the next week." if a["span"] != "day" else day_phrase(start, self.today) + ".")
        if sched.get("savedAt"):
            text += f"\n\n{sched.get('warning', '')}"
        self.out.append(text)

    def do_plan(self, a: dict) -> None:
        """Prep: each session's guided worksheet and eval, leaving alone what's already made."""
        tz = self.ctx.now.tzinfo
        d = dt.date.fromisoformat(a["date"])
        only = {n.lower() for n in a.get("only") or []}
        all_ = calendar_ics.sessions_on(calendar_ics.load_schedule(self.ctx.ws), d, tz)
        evs = [e for e in all_ if e.get("student") and (not only or e["student"].lower() in only)]
        seen = {e["student"].lower() for e in evs}
        evs += [{"student": n, "start": None} for n in a.get("only") or [] if n.lower() not in seen]
        notes = [f"“{e['summary']}” matches nobody on your roster, so I made nothing for it." for e in all_ if not e.get("student")] if not only else []
        if not evs:
            self.out += [f"No sessions {day_phrase(d, self.today)}.", *notes]
            return
        done: set[str] = set()
        ready = []
        for e in evs:
            try:
                s = self.student(e["student"])
            except StopIteration:
                continue
            if s["name"] in done:
                continue  # two sessions in one day share the day's documents
            done.add(s["name"])
            for t in ("Guided", "Eval"):  # written but never built: build it, don't write another
                src, pdf = self.papers.src(s["name"], a["date"], t), f"material/{a['date']}/{s['name']}_{a['date']}_{t}.pdf"
                if src.exists() and not (self.ctx.ws / pdf).exists() and build.build_source(self.ctx.ws, src).ok:
                    self.files.append(pdf)
            made = [t for t in ("Guided", "Eval") if (self.ctx.ws / "material" / a["date"] / f"{s['name']}_{a['date']}_{t}.pdf").exists()]
            again = len(made) == 2 and len(evs) == 1 and bool(only)  # asked for this one student: make it again
            if len(made) == 2 and not again:
                ready.append(s["name"])
                continue
            when = ""
            if e.get("start"):
                st, mins = calendar_ics.event_start(e, tz), calendar_ics.event_minutes(e)
                when = f" ({clock(st.hour * 60 + st.minute)}" + (f", {mins} min" if mins else "") + ")"
            if not s.get("covered") and not any(x.get("coverNextSession") for x in s.get("subjects") or [s]):
                notes.append(f"Nothing is checked off for {s['name']} yet, so this starts at the top of the map. Tick what {s['name']} already knows on the **Students** page.")
            if e.get("subjectsBy") == "no-day":
                notes.append(f"{s['name']}'s subjects have weekdays, but none is this session's day, so it covers all of them.")
            for doc in ("Guided", "Eval"):
                if doc not in made or again:
                    self.papers.do({"op": "paper", "do": "make", "doc": doc, "student": s["name"], "date": a["date"], "when_at": when, "parts": [], "redo": again})
        self.papers.flush()
        if ready:
            self.out.append(f"Already made: {', '.join(ready)}." + (" To make one again, prep just that student." if len(ready) > 1 or len(evs) > 1 else ""))
        self.out += notes
