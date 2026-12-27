"""One message in, one reply out."""
from __future__ import annotations

import datetime as dt
import re
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path

from .. import maps, roster
from . import grading, local
from .actions import Doer, Reply
from .model import ModelError
from .topics import Ask, Unclear
from .understand import understand


@dataclass
class Context:
    ws: Path
    text: str
    now: dt.datetime
    kind: str = "chat"                 # chat | prep | feedback
    student: str | None = None         # the one selected in the app
    date: str | None = None            # the session selected with them
    only: list[str] = field(default_factory=list)  # prep: just these students
    answers: dict = field(default_factory=dict)    # what the tutor picked, by question key
    pending: dict | None = None        # the question the last reply asked
    attachments: bool = False
    typed: str = ""                    # feedback: the student's eval answers, or which were missed
    document: str | None = None        # the document open on screen
    last_doc: str | None = None        # the kind of document this conversation touched last
    pictures: list[str] = field(default_factory=list)  # attached photos (workspace paths)
    history: str = ""                  # the last few messages of this conversation, for the model
    model: Callable | None = None      # gives the local model (offline/model.py) when there is one to use
    writer: Callable | None = None     # writes new problems (offline/local.py)
    say: Callable[[str], None] = lambda text: None  # progress, for long jobs
    stopped: Callable[[], bool] = lambda: False     # did the tutor press Stop?


CANCEL = re.compile(r"^(?:cancel|never ?mind|none(?: of (?:them|these|those))?|neither|stop|forget it|nothing)[.!]*$", re.I)
ALL = re.compile(r"^(?:all(?: of (?:them|these|those|it))?|both(?: of them)?|everything|every one|each)[.!]*$", re.I)


def pick(text: str, pending: dict) -> list[str] | str | None:
    """Read an answer to a numbered question: ids, "cancel", or None when it isn't an answer."""
    t = text.strip().rstrip(".!").strip()
    opts = pending["options"]
    low = t.lower()
    if [o for o in opts if o["label"].lower() == low]:
        return list(next(o for o in opts if o["label"].lower() == low)["ids"])
    if pending.get("numbered"):  # the choices are problem numbers, so "3 and 5" means those
        if re.fullmatch(r"none(?: of (?:them|these|those))?|neither", low):
            return []
        if not ALL.match(t):
            by = {o["label"]: o["ids"] for o in opts}
            ns = re.findall(r"\d+", low)
            return list(dict.fromkeys(i for n in ns for i in by[n])) if ns and all(n in by for n in ns) and re.fullmatch(r"(?:[\d\s,&]|and|just|only|#)+", low) else None
    if CANCEL.match(t):
        return "cancel"
    if pending.get("multi") and ALL.match(t):
        return list(dict.fromkeys(i for o in opts for i in o["ids"]))
    exact = [o for o in opts if o["label"].lower() == low]
    if not exact and len(opts) == 2 and not pending.get("multi"):
        yn = {"y": 0, "yes": 0, "yeah": 0, "yep": 0, "sure": 0, "ok": 0, "okay": 0, "n": 1, "no": 1, "nope": 1}
        if low in yn and opts[0]["label"].lower().startswith("yes"):
            exact = [opts[yn[low]]]
    if exact:
        return list(exact[0]["ids"])
    if re.fullmatch(r"(?:#|no\.? |number |option )?\d+(?:\s*(?:,|and|&|-|–|to| )\s*(?:and )?#?\d+)*", low):
        nums: list[int] = []
        for a, b in re.findall(r"(\d+)(?:\s*(?:-|–|to)\s*(\d+))?", low):
            nums += list(range(int(a), int(b or a) + 1))
        if nums and all(1 <= n <= len(opts) for n in nums) and (pending.get("multi") or len(nums) == 1):
            return list(dict.fromkeys(i for n in nums for i in opts[n - 1]["ids"]))
        return None
    part = [o for o in opts if len(low) >= 3 and low in o["label"].lower()]
    return list(part[0]["ids"]) if len(part) == 1 else None


def _graded(ctx: Context, cat, data: dict, notes: list[dict]) -> dict:
    """Feedback's answers as an action. What the notes say wins: topics reached, homework or none."""
    s = next(x for x in data["students"] if x.get("name", "").lower() == ctx.student.lower())
    try:
        a = grading.action(ctx, cat, s, ctx.typed)
    except Unclear as e:
        return {"op": "claude", "text": "grade the eval answers", "why": str(e), "graded": True}
    a["cover"] = not any(x["op"] in ("cover", "keep") for x in notes)
    a["homework"] = not re.search(r"\bno (?:homework|hw)\b|\b(?:don'?t|do not|skip)\b[^.]{0,30}\b(?:homework|hw)\b", ctx.text, re.I) \
        and not any(x["op"] == "paper" and x["doc"] == "Homework" for x in notes)
    return a


def _once(get: Callable | None) -> Callable | None:
    """Connect to the local model the first time it's needed, and only once a message."""
    if not get:
        return None
    got: list = []

    def model():
        if not got:
            got.append(get())
        return got[0]
    return model


def _again(ctx: Context, p: dict, **kw) -> Context:
    return replace(ctx, text=p["text"], kind=p.get("kind", ctx.kind), student=p.get("student"), date=p.get("date"), typed=p.get("typed", ""),
                   answers=p.get("answers", {}), pending=None, **kw)


def handle(ctx: Context) -> Reply:
    if ctx.pending:
        p = ctx.pending
        got = pick(ctx.text, p)
        if got == "cancel" or got == [] and p["key"] in ("@model", "@photo"):
            return Reply("OK, nothing changed." if p["key"] != "@photo" else "OK, nothing changed. Type the answers under **Feedback** instead, one to a line.")
        if got is not None:
            if p["key"] == "@model":
                return replace(Doer(_again(ctx, p), maps.load(ctx.ws), roster.load(ctx.ws)).run(p["actions"]), answered=True)
            if p["key"] == "@photo":
                return replace(handle(replace(_again(ctx, p), pictures=[])), answered=True)
            ctx = _again(ctx, {**p, "answers": {**p.get("answers", {}), p["key"]: got}})
            return replace(handle(ctx), answered=True)
        ctx = replace(ctx, pending=None)  # not an answer: a new message
    data, cat = roster.load(ctx.ws), maps.load(ctx.ws)
    ctx = replace(ctx, model=_once(ctx.model))
    if ctx.model and not ctx.writer:
        ctx.writer = local.Writer(ctx, cat, ctx.model)
    if ctx.kind == "prep":
        return Doer(ctx, cat, data).run([{"op": "plan", "date": ctx.date or ctx.now.date().isoformat(), "only": ctx.only}])
    if ctx.pictures and not ctx.typed and ctx.kind == "feedback":
        r = _photo(ctx, data)
        if r:
            return r
    ask: list[dict] = []
    try:
        actions = understand(ctx, data, cat)
        if ctx.typed and ctx.student:
            actions.append(_graded(ctx, cat, data, actions))
        if ctx.model and any(a["op"] == "claude" and not a.get("graded") for a in actions) and not ctx.attachments and ctx.model():
            ctx.say("Reading that with the local model…")
            try:
                actions, ask = local.read_request(ctx, data, cat, actions, ctx.model())
            except ModelError as e:
                actions.append({"op": "say", "text": str(e)} if not ctx.stopped() else {"op": "say", "text": ""})
    except Ask as q:
        rows = [f"{i}. {o['label']}" for i, o in enumerate(q.options, 1)]
        tail = "Reply with a number" + (", several (“1 and 3”) or “all”." if q.multi and len(q.options) > 1 else ".")
        if getattr(q, "numbered", False):
            rows, tail = [], "Reply with their numbers, “all” or “none”."
        elif q.key == "@grade":
            rows, tail = [], ""
        return Reply(f"{q.question}\n\n" + "\n".join(rows) + ("\n\n" if rows else "") + f"{tail} Nothing has changed yet.".strip(), choices=[o["label"] for o in q.options],
                     pending={"options": q.options, "multi": q.multi, "key": q.key, "text": ctx.text, "kind": ctx.kind,
                              "student": ctx.student, "date": ctx.date, "typed": ctx.typed, "answers": ctx.answers, "numbered": getattr(q, "numbered", False)})
    if ctx.attachments:
        actions.append({"op": "claude", "text": "read the attached files", "why": ""})
    r = Doer(ctx, cat, data).run(actions) if actions or not ask else Reply("")
    if ask and not r.stopped:
        todo = "; ".join(local.in_words(cat, a) for a in ask)
        r.text = (r.text + "\n\n" if r.text else "") + f"**Should I also do this?** {todo[:1].upper()}{todo[1:]}." if r.text else f"I read this with the local model. **Should I do this?** {todo[:1].upper()}{todo[1:]}."
        r.choices = ["Yes", "No"]
        r.pending = {"options": [{"label": "Yes", "ids": ["yes"]}, {"label": "No", "ids": []}], "multi": False, "key": "@model", "actions": ask, "text": ctx.text,
                     "kind": ctx.kind, "student": ctx.student, "date": ctx.date}
    return r


def _photo(ctx: Context, data: dict) -> Reply | None:
    """Feedback with only a photo: the local model reads the answers, and the tutor checks its reading before anything is graded."""
    got = grading.source(ctx.ws, ctx.student, "Eval", ctx.date or ctx.now.date().isoformat())
    m = ctx.model() if ctx.model and got else None
    if not m or not m.sees():
        return None
    try:
        typed = local.read_photos(ctx, got[1].qs, m)
    except ModelError as e:
        return Reply(str(e) + " You can type the answers instead, one to a line.")
    return Reply("I read these answers from the photo:\n\n" + "\n".join("- **" + ln.replace(". ", "** ", 1) for ln in typed.splitlines()) + "\n\n**Is that right?** Then I'll grade them. Nothing has changed yet.",
                 choices=["Yes, grade them", "No"],
                 pending={"options": [{"label": "Yes, grade them", "ids": ["yes"]}, {"label": "No", "ids": []}], "multi": False, "key": "@photo", "text": ctx.text,
                          "kind": "feedback", "student": ctx.student, "date": ctx.date, "typed": typed})
