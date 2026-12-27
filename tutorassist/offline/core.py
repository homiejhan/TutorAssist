"""One message in, one reply out."""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from .. import maps, roster
from .actions import Doer, Reply
from .topics import Ask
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
    graded: bool = False               # feedback with eval answers to mark


CANCEL = re.compile(r"^(?:cancel|never ?mind|none(?: of (?:them|these|those))?|neither|stop|forget it|nothing)[.!]*$", re.I)
ALL = re.compile(r"^(?:all(?: of (?:them|these|those|it))?|both(?: of them)?|everything|every one|each)[.!]*$", re.I)


def pick(text: str, pending: dict) -> list[str] | str | None:
    """Read an answer to a numbered question: ids, "cancel", or None when it isn't an answer."""
    t = text.strip().rstrip(".!").strip()
    opts = pending["options"]
    if CANCEL.match(t):
        return "cancel"
    if pending.get("multi") and ALL.match(t):
        return list(dict.fromkeys(i for o in opts for i in o["ids"]))
    low = t.lower()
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


def handle(ctx: Context) -> Reply:
    if ctx.pending:
        got = pick(ctx.text, ctx.pending)
        if got == "cancel":
            return Reply("OK, nothing changed.")
        if got is not None:
            p = ctx.pending
            ctx = replace(ctx, text=p["text"], kind=p.get("kind", ctx.kind), student=p.get("student"), date=p.get("date"),
                          graded=p.get("graded", False), answers={**p.get("answers", {}), p["key"]: got}, pending=None)
            return replace(handle(ctx), answered=True)
        ctx = replace(ctx, pending=None)  # not an answer: a new message
    data, cat = roster.load(ctx.ws), maps.load(ctx.ws)
    if ctx.kind == "prep":
        return Doer(ctx, cat, data).run([{"op": "plan", "date": ctx.date or ctx.now.date().isoformat(), "only": ctx.only}])
    try:
        actions = understand(ctx, data, cat)
    except Ask as q:
        rows = [f"{i}. {o['label']}" for i, o in enumerate(q.options, 1)]
        tail = "Reply with a number" + (", several (“1 and 3”) or “all”." if q.multi and len(q.options) > 1 else ".")
        return Reply(f"{q.question}\n\n" + "\n".join(rows) + f"\n\n{tail} Nothing has changed yet.", choices=[o["label"] for o in q.options],
                     pending={"options": q.options, "multi": q.multi, "key": q.key, "text": ctx.text, "kind": ctx.kind,
                              "student": ctx.student, "date": ctx.date, "graded": ctx.graded, "answers": ctx.answers})
    if ctx.graded:
        actions.append({"op": "claude", "text": "grade the eval answers", "why": ""})
    if ctx.attachments:
        actions.append({"op": "claude", "text": "read the attached files", "why": ""})
    return Doer(ctx, cat, data).run(actions)
