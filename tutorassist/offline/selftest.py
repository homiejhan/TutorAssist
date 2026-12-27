"""How well does a local model do these jobs? ``tutor model test`` (or Settings → Test it).

Runs on a made-up student in a temporary folder: nothing in the real workspace is read or
changed. Requests the rules can't read are given to the model and its steps compared with what
was meant; then it writes problems, and exact math counts how many are right.
"""
from __future__ import annotations

import datetime as dt
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from .. import maps, roster, workspace
from . import local, papers
from .core import Context
from .model import Model, ModelError, connect
from .papers import Part
from .understand import understand

NOW = dt.datetime(2026, 10, 20, 17, 0, tzinfo=dt.timezone.utc)
DAY = "2026-10-20"
STUDENT = {"name": "Ana", "subject": "Algebra II", "hw": True, "covered": [f"A2.1.{i}" for i in range(1, 8)] + [f"A2.2.{i}" for i in range(1, 6)],
           "coverNextSession": ["A2.5.4: Composition of Functions", "A2.5.5: Inverse Functions"]}


def _docs(acts, doc=None, do=None):
    return [a for a in acts if a["op"] == "paper" and (not doc or a["doc"] == doc) and (not do or a["do"] in do)]


def _topics(acts) -> set[str]:
    return {t for a in acts for p in a.get("parts") or [] for t in p["topics"]} | {t for a in acts for t in a.get("ids") or []}


def _nums(acts) -> set[int]:
    return {n for a in acts for n in a.get("nums") or []}


def _doc(doc: str, *do: str, topics=(), nums=(), total=0, extra: Callable[[dict], bool] = lambda a: True):
    """One change to one document. The topics must be these (or, with none given, anything)."""
    def fits(a):
        if a["op"] != "paper" or a["doc"] != doc or a["do"] not in do or nums and set(a["nums"]) != set(nums):
            return False
        size = a.get("total") or sum(p.get("n") or 0 for p in a.get("parts") or []) or len(a.get("nums") or [])
        return (not topics or _topics([a]) == set(topics)) and (not total or size == total) and extra(a)
    return fits


def _rec(op: str, *ids: str, field: str = "", value=None):
    return lambda a: a["op"] == op and (not ids or list(a["ids"])[: len(ids)] == list(ids) and len(a["ids"]) <= len(ids) + 1) and (not field or a["field"] == field) and (value is None or a["value"] == value)


def _exactly(*want, left: bool = False):
    """Every step that was meant and no other: a step nobody asked for is a wrong reading, however good the rest."""
    def good(now, record):
        acts = [a for a in now + record if a["op"] not in ("say", "claude")]
        spare = list(want)
        for a in acts:
            k = next((i for i, w in enumerate(spare) if w(a)), None)
            if k is None:
                return False
            spare.pop(k)
        return not spare and (not left or any(a["op"] == "claude" for a in now))
    return good


def _either(*goods):
    return lambda n, r: any(g(n, r) for g in goods)


INVERSE, COMPOSE, DETERMINANT, MATRICES = "A2.5.5", "A2.5.4", "A2.2.6", "A2.2.5"
_strong = lambda *ids: _either(_exactly(_rec("note", field="strengths")), _exactly(_rec("cover", *ids)), _exactly(_rec("note", field="strengths"), _rec("cover", *ids)))  # noqa: E731
_weak = _exactly(_rec("note", field="weaknesses"))
_styled = lambda a: any(re.search(w, p.get("style", ""), re.I) for p in a["parts"] for w in ("bill", "restaurant"))  # noqa: E731

# (what the tutor types, what a right reading looks like). None of these is in the prompt's examples.
CASES: list[tuple[str, Callable[[list, list], bool]]] = [
    ("whip up something for tonight: a handful of inverse function ones and then a couple of composition", _exactly(_doc("Homework", "make", topics=(INVERSE, COMPOSE)))),
    ("those last two on the eval were brutal, tone them down", _exactly(_doc("Eval", "swap", nums=(5, 6)))),
    ("negatives keep tripping her up", _weak),
    ("she has inverses down cold now", _strong(INVERSE)),
    ("I'd rather hit determinants before anything else when I see her again", _exactly(_rec("queue", DETERMINANT))),
    ("scrap 2 and 5 from that quiz", _exactly(_doc("Eval", "remove", nums=(2, 5)))),
    ("could you draw a picture of a dog at the top of the eval", _exactly(left=True)),
    ("her parents don't want her getting homework anymore", _exactly(_rec("hw", value=False))),
    ("jot down a couple of sentences I can text her mom about today", _exactly(lambda a: a["op"] == "write")),
    ("toss three problems about splitting a restaurant bill onto tonight's homework", _exactly(_doc("Homework", "add", "make", total=3, extra=_styled))),
    ("long day, glad that one went well", _exactly()),
    ("give the quiz some more inverse stuff, like four", _exactly(_doc("Eval", "add", topics=(INVERSE,), total=4))),
    ("number 3 on the eval is way over her head, find something gentler", _exactly(_doc("Eval", "swap", nums=(3,)))),
    ("she's fuzzy on which function goes on the inside when she composes", _weak),
    ("kick things off next time with a refresher on inverses", _exactly(_rec("queue", INVERSE))),
    ("mom says homework is fine again", _exactly(_rec("hw", value=True))),
    ("the font on that worksheet is tiny", _exactly(left=True)),
    ("explain to me in two lines why an inverse reflects over y = x", _exactly(lambda a: a["op"] == "write")),
    ("ditch the last problem on the quiz", _exactly(_doc("Eval", "remove", nums=(6,)))),
    ("augmented matrices finally clicked for her today", _strong(MATRICES)),
    ("traffic was awful on the way over", _exactly()),
    ("she could use eight composition ones to chew on tonight", _exactly(_doc("Homework", "make", "add", topics=(COMPOSE,), total=8))),
    ("she rushes and drops the parentheses when she plugs in", _weak),
    ("no clue what got into her today but she was so quiet", _exactly()),
]
LOAD_LIMIT, READ_LIMIT, WRITE_LIMIT = 300, 90, 240  # seconds: slower than this is no use in the app
WRITING = ["A1.2.1", "A1.9.3", "A2.5.5", "PA.3.4"]


def run(name: str, say: Callable[[str], None] = lambda t: None, stopped: Callable[[], bool] = lambda: False) -> dict:
    """{"model", "read", "readOf", "wrote", "wroteOf", "sure", "speed", "seconds", "rows"}"""
    m = connect(name, stopped=stopped)
    if not m:
        raise ModelError(f"{name} isn't available. Is Ollama running, and is the model downloaded?")
    root = Path(tempfile.mkdtemp(prefix="tutorassist-test-"))
    clock = time.monotonic  # stands still while the computer sleeps
    t0, rows = clock(), []
    awake = _stay_awake()
    try:
        ws = root / "ws"
        workspace.create(ws)
        roster.upsert_student(ws, dict(STUDENT))
        data, cat = roster.load(ws), maps.load(ws)
        ctx = Context(ws=ws, text="", now=NOW, student="Ana", date=DAY)
        _page(ctx, cat)
        say("Loading the model…")  # the first answer waits for it, which says nothing about reading
        m.deadline = clock() + LOAD_LIMIT
        m.chat("Reply with one word.", "Ready?", limit=5)
        t0, m.tokens, m.seconds = clock(), 0, 0.0
        right = 0
        for i, (text, good) in enumerate(CASES, 1):
            say(f"Reading requests ({i} of {len(CASES)})…")
            c = replace(ctx, text=text)
            t = clock()
            m.deadline = t + READ_LIMIT
            try:
                now, record = local.read_request(c, data, cat, understand(c, data, cat), m)
                ok = bool(good(now, record))
                got = _said(now + record)
            except ModelError as e:
                ok, got = False, str(e)
            right += ok
            rows.append({"ask": text, "ok": ok, "got": got, "seconds": round(clock() - t, 1)})
        w = local.Writer(replace(ctx, stopped=stopped), cat, lambda: m)
        asked = kept = sure = 0
        for i, tid in enumerate(WRITING, 1):
            say(f"Writing problems ({i} of {len(WRITING)})…")
            t, qs, got = clock(), [], []
            m.deadline = t + WRITE_LIMIT
            try:
                got = m.ask(local.WRITE, w._ask(Part([tid]), tid, 4, []), local.WRITE_SCHEMA, temperature=.6, limit=2600).get("problems") or []
                qs = [q for d in got if isinstance(d, dict) and (q := local.check(d, ws, m))]
                note = ""
            except ModelError as e:
                note = str(e)
            asked, kept, sure = asked + max(len(got), 4 if note else 0), kept + len(qs), sure + sum(q.src == "model" for q in qs)
            rows.append({"ask": f"Write 4 problems: {papers.title_of(cat, tid)}", "ok": len(qs) >= 2, "seconds": round(clock() - t, 1),
                         "got": f"{len(got)} written, {len(qs)} kept. {note}" + " / ".join(q.text for q in qs)[:400] + _dropped(got, qs)})
        return {"model": name, "read": right, "readOf": len(CASES), "wrote": kept, "wroteOf": asked, "sure": sure, "speed": round(m.tokens / m.seconds, 1) if m.seconds else 0,
                "seconds": round(clock() - t0), "rows": rows}
    finally:
        if awake:
            awake.terminate()
        shutil.rmtree(root, ignore_errors=True)


def _stay_awake():
    """Keep a Mac from dozing off halfway (closing the lid still does)."""
    try:
        return subprocess.Popen(["caffeinate", "-i"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if sys.platform == "darwin" else None
    except OSError:
        return None


def _dropped(got: list, qs: list) -> str:
    kept = {q.text for q in qs}
    bad = [d for d in got if isinstance(d, dict) and str(d.get("problem", "")).strip() not in kept]
    return "".join(f"\n    dropped: {d.get('problem')} → {d.get('answer')} {d.get('check')}" for d in bad)[:900]


def _page(ctx, cat) -> None:
    """Today's worksheet and eval, as text (nothing is built)."""
    import random
    d = ctx.ws / ".work" / "sources" / DAY
    d.mkdir(parents=True, exist_ok=True)
    pick = papers.Picker(cat, papers.Seen(ctx.ws, "Ana"), random.Random(4))
    ts = ["A2.5.4", "A2.5.5", "A2.2.5"]
    (d / "Ana_Guided.txt").write_text(papers.guided(cat, STUDENT, DAY, ts, "Algebra II", pick).dump(), encoding="utf-8")
    qs = papers.problems([Part([t]) for t in ts], 6, pick)
    (d / "Ana_Eval.txt").write_text(papers.Paper(papers.head(cat, "Eval", STUDENT, DAY, ts, "Algebra II"), qs).dump(), encoding="utf-8")


def _said(acts: list[dict]) -> str:
    out = []
    for a in acts:
        if a["op"] == "paper":
            out.append(f"{a['do']} {a['doc']}" + (f" #{a['nums']}" if a.get("nums") else "") + (f" total {a['total']}" if a.get("total") else "") + "".join(
                f" [{p.get('n') or '·'} × {p['drill'] or ','.join(p['topics'][:3])}{' (' + p['style'] + ')' if p.get('style') else ''}]" for p in a.get("parts") or []))
        elif a["op"] == "claude":
            out.append(f"left: {a['text']}")
        elif a["op"] != "say":
            out.append(f"{a['op']} {a.get('field', '')} {','.join(a.get('ids') or [])} {a.get('text', '')}{a.get('value', '')}".strip())
    return "; ".join(out) or "nothing"


def report(r: dict) -> str:
    lines = [f"# {r['model']}", "", f"- Read {r['read']} of {r['readOf']} requests as they were meant", f"- Problems: {r['wrote']} of {r['wroteOf']} kept ({r['sure']} confirmed by exact math)",
             f"- {r['speed']} tokens a second; the whole test took {r['seconds']} s", ""]
    return "\n".join(lines + [f"- {'✓' if x['ok'] else '✗'} ({x['seconds']} s) {x['ask']}\n    {x['got']}" for x in r["rows"]]) + "\n"


def verdict(r: dict) -> str:
    """One line for Settings."""
    good = r["read"] >= r["readOf"] * .75 and r["wrote"] >= r["wroteOf"] * .5
    return f"Understood {r['read']} of {r['readOf']} test requests, and {r['wrote']} of the {r['wroteOf']} problems it wrote passed the checks. " + ("It’s a good fit." if good else "Another model may do better.")
