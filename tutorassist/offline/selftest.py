"""How well does a local model do these jobs? ``tutor model test`` (or Settings → Test it).

Runs on a made-up student in a temporary folder: nothing in the real workspace is read or
changed. Requests the rules can't read are given to the model and its steps compared with what
was meant; then it writes problems, and exact math counts how many are right.
"""
from __future__ import annotations

import datetime as dt
import shutil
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


# (what the tutor types, what a right reading looks like)
CASES: list[tuple[str, Callable[[list, list], bool]]] = [
    ("whip up something for tonight: a handful of inverse function ones and then a couple of composition", lambda n, r: {"A2.5.5", "A2.5.4"} <= _topics(_docs(n, "Homework")) and not r),
    ("those last two on the eval were brutal, tone them down", lambda n, r: _nums(_docs(n, "Eval", ("swap",))) == {5, 6}),
    ("negatives keep tripping her up", lambda n, r: any(a["op"] == "note" and a["field"] == "weaknesses" for a in r)),
    ("she has inverses down cold now", lambda n, r: any(a["op"] in ("note", "cover") for a in r) and not any(a.get("field") == "weaknesses" for a in r)),
    ("I'd rather hit determinants before anything else when I see her again", lambda n, r: any(a["op"] == "queue" and "A2.2.6" in a["ids"] for a in r)),
    ("scrap 2 and 5 from that quiz", lambda n, r: _nums(_docs(n, "Eval", ("remove",))) == {2, 5}),
    ("could you draw a picture of a dog at the top of the eval", lambda n, r: not _docs(n) and not r and any(a["op"] == "claude" for a in n)),
    ("her parents don't want her getting homework anymore", lambda n, r: any(a["op"] == "hw" and not a["value"] for a in r)),
    ("jot down a couple of sentences I can text her mom about today", lambda n, r: any(a["op"] == "write" for a in n) and not _docs(n) and not r),
    ("toss three problems about splitting a restaurant bill onto tonight's homework", lambda n, r: bool(_docs(n, "Homework", ("add", "make"))) and not _docs(n, "Eval")),
    ("long day, glad that one went well", lambda n, r: not _docs(n) and not r),
    ("give the quiz some more inverse stuff, like four", lambda n, r: "A2.5.5" in _topics(_docs(n, "Eval", ("add", "make"))) and not _docs(n, "Homework")),
]
WRITING = ["A1.2.1", "A1.9.3", "A2.5.5", "PA.3.4"]


def run(name: str, say: Callable[[str], None] = lambda t: None, stopped: Callable[[], bool] = lambda: False) -> dict:
    """{"model", "read", "readOf", "wrote", "wroteOf", "sure", "speed", "seconds", "rows"}"""
    m = connect(name, stopped=stopped)
    if not m:
        raise ModelError(f"{name} isn't available. Is Ollama running, and is the model downloaded?")
    root = Path(tempfile.mkdtemp(prefix="tutorassist-test-"))
    t0, rows = time.time(), []
    try:
        ws = root / "ws"
        workspace.create(ws)
        roster.upsert_student(ws, dict(STUDENT))
        data, cat = roster.load(ws), maps.load(ws)
        ctx = Context(ws=ws, text="", now=NOW, student="Ana", date=DAY)
        _page(ctx, cat)
        right = 0
        for i, (text, good) in enumerate(CASES, 1):
            say(f"Reading requests ({i} of {len(CASES)})…")
            c = replace(ctx, text=text)
            t = time.time()
            try:
                now, record = local.read_request(c, data, cat, understand(c, data, cat), m)
                ok = bool(good(now, record))
                got = _said(now + record)
            except ModelError as e:
                ok, got = False, str(e)
            right += ok
            rows.append({"ask": text, "ok": ok, "got": got, "seconds": round(time.time() - t, 1)})
        w = local.Writer(replace(ctx, stopped=stopped), cat, lambda: m)
        asked = kept = sure = 0
        for i, tid in enumerate(WRITING, 1):
            say(f"Writing problems ({i} of {len(WRITING)})…")
            t = time.time()
            got = m.ask(local.WRITE, w._ask(Part([tid]), tid, 4, []), local.WRITE_SCHEMA, temperature=.6, limit=2600).get("problems") or []
            qs = [q for d in got if isinstance(d, dict) and (q := local.check(d, ws, m))]
            asked, kept, sure = asked + len(got), kept + len(qs), sure + sum(q.src == "model" for q in qs)
            rows.append({"ask": f"Write 4 problems: {papers.title_of(cat, tid)}", "ok": len(qs) >= 2, "seconds": round(time.time() - t, 1),
                         "got": f"{len(got)} written, {len(qs)} kept. " + " / ".join((q.text if q in qs else "") for q in qs)[:400] + _dropped(got, qs)})
        return {"model": name, "read": right, "readOf": len(CASES), "wrote": kept, "wroteOf": asked, "sure": sure, "speed": round(m.tokens / m.seconds, 1) if m.seconds else 0,
                "seconds": round(time.time() - t0), "rows": rows}
    finally:
        shutil.rmtree(root, ignore_errors=True)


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
