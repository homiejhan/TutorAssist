"""What the local model is asked to do, and how its answers are checked before they're used.

See ``model.py`` for the connection. Everything here treats the model as a careless helper: a
topic it names must be on a map, a problem number must be on the page, a new problem's answer
must survive exact math or a second solve, and a change to a student's record waits for the
tutor's yes.
"""
from __future__ import annotations

import base64
import json
import re
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from .. import maps
from . import bank, drills, grading, mathcheck, papers
from .model import Model, ModelError
from .papers import Part, Q
from .topics import Ask, Finder, Unknown

RECORD = {"cover", "uncover", "queue", "note", "hw", "status"}  # steps that change a student's record
LEVELS = {"easier": 1, "harder": 3}

# --------------------------------------------------------------------------- reading a request
READ = """You turn a private tutor's message into steps for the TutorAssist app. Reply with JSON only.

Steps ("do"):
- make: a new document. "document" is guided, eval or homework. "items" says what's in it.
- add: more problems (or, on a guided worksheet, more topics) on a document that exists.
- replace: swap the problems numbered in "problems" for new ones. "items" says on what, or leave it empty for the same topics.
- remove: take out the problems numbered in "problems".
- resize: change how many problems a document has, to "total".
- cover: topics the student has now been taught (check them off). uncover: take that back.
- next: topics to teach next session, in "items".
- strength / weakness: a note about the student, in "text", as a short statement that is true now.
- homework_on / homework_off: whether this student gets homework.
- write: a short piece of writing for the tutor to read (a note to a parent, an explanation, ideas). Put what to write in "text".

Rules:
- "topic" in an item must be an ID from the TOPICS list, copied exactly (like A2.5.4), or a skill from the SKILLS list.
- "count" is how many problems on that topic. 0 means a fair share.
- "level" is "", "easier" or "harder". "style" is "" unless the tutor asks for a special kind of problem ("word problems about money", "ask them to explain each step").
- Leave out every field a step doesn't need.
- Do only what the message asks. Most messages need one step. Never add steps the tutor didn't ask for: a remark about the day needs none.
- Trouble, confusion or mistakes are a weakness. Something they can do now is a strength.
- "Tonight" or "at home" means homework. "Quiz" means eval.
- Put any part you can't turn into these steps in "left", in the tutor's words: pictures, page layout, attached files, anything unclear.
- Thanks, reasons and background need no step.

Examples (the IDs are made up):
"he keeps mixing up slope and intercept" → {"steps":[{"do":"weakness","text":"mixes up slope and intercept"}],"left":[]}
"cook up five on circles for tonight" → {"steps":[{"do":"make","document":"homework","items":[{"topic":"XX.4.1","count":5}]}],"left":[]}
"number 7 on the quiz is too much for him" → {"steps":[{"do":"replace","document":"eval","problems":[7],"items":[{"level":"easier"}]}],"left":[]}
"put two about a road trip on the homework" → {"steps":[{"do":"add","document":"homework","items":[{"count":2,"style":"about a road trip"}]}],"left":[]}
"let's open with vectors next week" → {"steps":[{"do":"next","items":[{"topic":"XX.9.2"}]}],"left":[]}
"make the title purple" → {"steps":[],"left":["make the title purple"]}
"what a week" → {"steps":[],"left":[]}"""

STEP = {"type": "object", "properties": {
    "do": {"type": "string", "enum": ["make", "add", "replace", "remove", "resize", "cover", "uncover", "next", "strength", "weakness", "homework_on", "homework_off", "write"]},
    "document": {"type": "string", "enum": ["", "guided", "eval", "homework"]},
    "items": {"type": "array", "items": {"type": "object", "properties": {
        "topic": {"type": "string"}, "count": {"type": "integer"}, "level": {"type": "string", "enum": ["", "easier", "harder"]}, "style": {"type": "string"}},
        "required": []}},
    "problems": {"type": "array", "items": {"type": "integer"}},
    "total": {"type": "integer"},
    "text": {"type": "string"}}, "required": ["do"]}
READ_SCHEMA = {"type": "object", "properties": {"steps": {"type": "array", "items": STEP}, "left": {"type": "array", "items": {"type": "string"}}}, "required": ["steps", "left"]}


def _topics(cat, f: Finder, extra: list[str], text: str) -> str:
    """A short list to pick from: today's, what's queued, what the message sounds like, and their neighbors on the map.

    Short on purpose. A small model reads 40 lines well and 170 badly, and slowly."""
    pool = list(f.pool) or list(cat.topics)
    at = next((i for i, t in enumerate(pool) if t not in f.covered), 0)
    on = set(pool)
    like = [t for _, t in maps.search(cat, text, limit=400) if t in on][:14]
    ids = [t for t in dict.fromkeys([*extra, *f.queue, *like, *pool[max(0, at - 6): at + 8]]) if t in cat.topics]
    return "\n".join(f"{t} {cat.topics[t].title}" + (" (covered)" if t in f.covered else "") for t in ids)


def _page(ctx, cat, s: dict, day: str, doc: str) -> str:
    try:
        p = papers.Paper.load((ctx.ws / ".work" / "sources" / day / f"{s['name']}_{doc}.txt").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return ""
    rows = [f"{i}. " + re.sub(r"\s+", " ", papers.BLOCK.sub("[picture]", q.text))[:80] for i, q in enumerate(p.qs[:30], 1)]
    return f"{papers.NAME[doc]} ({len(p.qs)} problems):\n" + "\n".join(rows)


def _steps(actions: list[dict]) -> list[dict]:
    """The rules' document actions in the model's terms, so it can see what's been read already."""
    names = {"make": "make", "add": "add", "swap": "replace", "remove": "remove", "count": "resize"}
    out = []
    for a in actions:
        if a["op"] == "paper" and a["do"] in names:
            out.append({"do": names[a["do"]], "document": a["doc"].lower(), "problems": a.get("nums") or [], "total": a.get("total") or 0, "text": "",
                        "items": [{"topic": p["drill"] or t, "count": p.get("n", 0) if i == 0 else 0, "level": {1: "easier", 3: "harder"}.get(p.get("level"), ""), "style": ""}
                                  for p in a.get("parts") or [] for i, t in enumerate((p["topics"] or [""])[:4])]})
    return out


def read_request(ctx, data: dict, cat, actions: list[dict], model: Model) -> tuple[list[dict], list[dict]]:
    """(actions to do now, record changes to confirm first)."""
    left = [a for a in actions if a["op"] == "claude"]
    name = ctx.student or next((a["student"] for a in actions if a.get("student")), None)
    if not name:
        named = [x["name"] for x in data["students"] if re.search(rf"(?<!\w){re.escape(x['name'])}(?!\w)", ctx.text, re.I)]
        name = named[0] if len(named) == 1 else None
    if not name:
        return actions, []
    s = next(x for x in data["students"] if x["name"].lower() == name.lower())
    f = Finder(cat, s, ctx.ws)
    day = ctx.date or ctx.now.date().isoformat()
    sh = f.sheet(day)
    pages = {k: _page(ctx, cat, s, day, k) for k in papers.KINDS}
    seen = next((k for k in papers.KINDS if f"_{k}" in (ctx.document or "")), "")
    already = _steps(actions)
    user = "\n\n".join(x for x in [
        f"STUDENT: {s['name']}, {maps.subject_label(s)}. Homework is {'on' if s.get('hw') else 'off'}.",
        "TODAY'S TOPICS: " + ", ".join(sh.ids if sh and sh.ids else f.queue[:3]) if (sh and sh.ids) or f.queue else "",
        "DOCUMENTS FOR THIS SESSION:\n" + "\n\n".join(p for p in pages.values() if p) if any(pages.values()) else "DOCUMENTS FOR THIS SESSION: none yet",
        f"ON SCREEN: the {papers.NAME[seen]}" if seen else "",
        "EARLIER IN THIS CONVERSATION:\n" + ctx.history if ctx.history else "",
        "TOPICS (ID and title):\n" + _topics(cat, f, sh.ids if sh else [], ctx.text),
        "SKILLS (quick practice): " + ", ".join(d.id for d in drills.DRILLS),
        "ALREADY READ from this message (repeat these steps in your answer, changed only where the rest of the message changes them):\n" + json.dumps(already) if already else "",
        "THE TUTOR'S MESSAGE:\n" + ctx.text.strip(),
        "STILL TO TURN INTO STEPS (the app has read the rest):\n" + "\n".join(f"- {a['text']}" for a in left),
    ] if x)
    got = model.ask(READ, user, READ_SCHEMA, limit=1400)
    got["steps"] = [st for st in got.get("steps") or [] if isinstance(st, dict) and (already or _asked(st, ctx.text, pages, s["name"]))]
    steps, bad = _checked(ctx, cat, s, f, got, pages)
    docs = [a for a in steps if a["op"] == "paper"]
    mine = [a for a in actions if a["op"] == "paper"]
    if docs:  # its reading of the documents replaces the rules', unless it lost one
        kinds = {(a["doc"], a["do"]) for a in docs}
        docs += [a for a in mine if (a["doc"], a["do"]) not in kinds and a["do"] == "make"]
    else:
        docs = mine
    others = [a for a in actions if a["op"] not in ("paper", "claude")]
    done = {(a["op"], t) for a in others for t in a.get("ids") or []}
    record = [a for a in steps if a["op"] in RECORD and not (a.get("ids") and all((a["op"], t) in done for t in a["ids"]))]
    texts = [a for a in steps if a["op"] == "write"]
    rest = [{"op": "claude", "text": t, "why": why} for t, why in bad]
    if not steps and not rest:
        rest = left
    now = [*others, *docs, *texts, *rest]
    if docs is not mine:
        now.append({"op": "say", "text": "The local model read part of this, so check it’s what you meant."})
    return now, record


_DOC = r"\b(?:guided|work\s?sheets?|evals?|evaluations?|quiz(?:zes)?|homeworks?|hw|questions?|problems?|numbers?|ones|practice|review|exercises?|tonight)\b"
_LOOKS = r"\b(?:draw|pictures?|images?|visuals?|drawings?|fonts?|colou?rs?|purple|bold|bigger|smaller|layout|margins?|(?:one|a single|1) page|title|logo)\b"
_WHY = {  # a step is kept only when the message has words that could mean it
    "cover": r"\b(?:cover|did|done|finish|taught|teach|check|went (?:over|through)|knows?|master|got|down|learn|crack|nail|click|understand)",
    "uncover": r"\b(?:uncheck|didn'?t|did not|never|not|undo|take back|forgot|again)",
    "next": r"\b(?:next|session|time|see (?:her|him|them)|before|start|open|begin|then|tomorrow|week|first|cover|move|go into)",
    "homework_on": r"\b(?:homework|hw)\b", "homework_off": r"\b(?:homework|hw)\b",
    "write": r"\b(?:write|jot|draft|note|text|e-?mail|message|explain|summar|sentences?|lines?|paragraph|describe|tell|ideas?|how|why|what|letter)",
}


_TROUBLE = r"\b(?:tripp|struggl|confus|mix(?:es|ed|ing)? up|drops?\b|forget|forgot|shaky|fuzzy|weak|mistake|trouble|stuck|rush|lost\b|careless|can'?t\b)"


def _asked(st: dict, text: str, pages: dict[str, str], name: str = "") -> bool:
    """Small models pad their answers with steps nobody asked for. Drop one the message has no words for."""
    low, do = text.lower().replace("’", "'"), st.get("do")
    if do in _WHY:
        return bool(re.search(_WHY[do], low))
    if do in ("strength", "weakness"):  # about the student, and in the message's own words
        stems = lambda t: {w[:5] for w in re.findall(r"[a-z]{4,}", t.lower())}  # noqa: E731
        return bool(re.search(r"\b(?:he|she|they|him|her|his|hers|their|them)\b", low) or stems(name) & stems(low)) and bool(stems(str(st.get("text") or "")) & (stems(low) - stems(name)))
    if do in ("make", "add", "replace", "remove", "resize"):
        if not re.search(_DOC, low) or re.search(_LOOKS, low) and not re.search(r"\b(?:questions?|problems?|ones|\d+)\b", low):
            return False
        page = pages.get({"guided": "Guided", "eval": "Eval", "homework": "Homework"}.get(str(st.get("document") or "").lower(), ""))
        if do == "make" and page:  # it would replace what's there
            return bool(re.search(r"\b(?:new|make|create|redo|another|fresh|generate|whip|build|write|remake|over|different|replace|cook|put together|do)\b", low))
    return True


def _checked(ctx, cat, s: dict, f: Finder, got: dict, pages: dict[str, str]) -> tuple[list[dict], list[tuple[str, str]]]:
    """Model steps → the app's actions. What names a topic or problem that isn't there is dropped and reported."""
    out: list[dict] = []
    bad = [(str(t)[:200], "") for t in got.get("left") or [] if str(t).strip()]
    skills = {d.id for d in drills.DRILLS}

    def ids(items) -> list[str]:
        ts = []
        for i in items:
            t = str(i.get("topic", "")).strip()
            m = maps.LEADING_ID_RE.match(t)
            if m and m.group(1) in cat.topics:
                ts.append(m.group(1))
            elif t and t not in skills:
                try:
                    ts += f.named(t, {})[:4]
                except (Unknown, Ask):
                    raise Unknown(t) from None
        return list(dict.fromkeys(ts))

    for st in got.get("steps") or []:
        if not isinstance(st, dict):
            continue
        do, items = st.get("do"), [i for i in st.get("items") or [] if isinstance(i, dict)]
        doc = {"guided": "Guided", "eval": "Eval", "homework": "Homework"}.get(str(st.get("document") or "").lower(), "")
        text = re.sub(r"\s+", " ", str(st.get("text") or "")).strip()
        try:
            if do in ("make", "add", "replace", "remove", "resize"):
                doc = doc or next((k for k, p in pages.items() if p), "Homework")
                size = len(re.findall(r"(?m)^\d+\. ", pages[doc]))
                nums = [n for n in st.get("problems") or [] if isinstance(n, int) and 1 <= n <= size]
                parts = []
                for i in items:
                    t = str(i.get("topic", "")).strip()
                    p = {"drill": t if t in skills else "", "topics": [] if t in skills or not t else ids([i]), "n": max(0, min(int(i.get("count") or 0), 100)),
                         "level": LEVELS.get(i.get("level"), 0), "word": False, "style": str(i.get("style") or "").strip()[:240], "label": ""}
                    if p["drill"] or p["topics"] or p["style"]:
                        parts.append(p)
                a = {"op": "paper", "student": s["name"], "subject": None, "doc": doc, "parts": parts, "total": max(0, min(int(st.get("total") or 0), 120)), "nums": nums}
                if do in ("replace", "remove") and not nums or do == "resize" and not a["total"]:
                    bad.append((f"{do} problems on the {papers.NAME[doc]}", "the local model didn't say which" if do != "resize" else "the local model didn't say how many"))
                    continue
                a["do"] = {"replace": "swap", "resize": "count"}.get(do, do)
                if do == "remove":  # what's left keeps its topics
                    a["parts"], a["total"] = [], 0
                if do == "make":
                    a["fresh"] = True
                if do == "replace" and parts and not any(p["n"] for p in parts):
                    a["total"] = len(nums)
                if do == "replace" and len(parts) == 1 and parts[0]["level"] and not parts[0]["topics"] and not parts[0]["drill"] and not parts[0]["style"]:
                    a["parts"], a["level"] = [], parts[0]["level"]
                out.append(a)
            elif do in ("cover", "uncover", "next"):
                ts = ids(items)
                if not ts:
                    raise Unknown("the topics")
                out.append({"op": do, "student": s["name"], "ids": ts} if do != "next" else {"op": "queue", "student": s["name"], "ids": ts, "mode": "front"})
            elif do in ("strength", "weakness") and text:
                out.append({"op": "note", "student": s["name"], "field": "strengths" if do == "strength" and not re.search(_TROUBLE, text, re.I) else "weaknesses", "text": text[:1].upper() + text[1:240]})
            elif do in ("homework_on", "homework_off"):
                out.append({"op": "hw", "student": s["name"], "value": do == "homework_on"})
            elif do == "write" and text:
                out.append({"op": "write", "student": s["name"], "text": text[:600]})
        except Unknown as e:
            bad.append((f"{do} {doc.lower()}".strip(), f"the local model named “{e}”, which I couldn’t find"))
        except (TypeError, ValueError):
            continue
    return out, bad


def in_words(cat, a: dict) -> str:
    """A record change, for the tutor to say yes to."""
    names = ", ".join(cat.topics[t].title for t in (a.get("ids") or [])[:6]) + (f" and {len(a['ids']) - 6} more" if len(a.get("ids") or []) > 6 else "")
    who = a["student"]
    return {"cover": f"check off {names} for {who}", "uncover": f"uncheck {names} for {who}", "queue": f"put {names} first in {who}’s next session",
            "note": f"add to {who}’s {a.get('field')}: {a.get('text')}", "hw": f"turn homework {'on' if a.get('value') else 'off'} for {who}",
            "status": f"set {who} to {a.get('value')}"}[a["op"]]


# --------------------------------------------------------------------------- writing problems
WRITE = """You write practice problems for a private tutor's worksheet. Reply with JSON only.

- Put all math in LaTeX between single dollar signs: $x^2 - 5x + 6 = 0$. Use \\frac, \\sqrt, \\cdot, \\le, \\pi. No other formatting, no numbering, no pictures.
- Each problem stands alone, has one clear answer, and uses numbers that work out nicely.
- "problem" is only what the student reads: never put the answer, a hint or the solution in it.
- "work" is the solution in two to four short steps. "answer" is only the final answer.
- "check" restates the problem's math so a computer can test your answer:
  kind "solve": given is the equation, result the solutions separated by commas.
  kind "inequality": given is the inequality, result the solution.
  kind "simplify": given is the expression, result what it equals (also for evaluating, expanding and factoring).
  kind "derivative" or "integral": given is the function, result its derivative or antiderivative.
  kind "definite": given is the integrand, from and to are the limits. kind "limit": to is what the variable approaches.
  kind "compute": for a word problem, given is the calculation that gives the answer, like 3 \\cdot 12 + 5.
  kind "none": when no calculation fits.
- "given" and "result" are LaTeX without dollar signs or words."""
WRITE_SCHEMA = {"type": "object", "properties": {"problems": {"type": "array", "items": {"type": "object", "properties": {
    "problem": {"type": "string"}, "work": {"type": "string"}, "answer": {"type": "string"},
    "check": {"type": "object", "properties": {
        "kind": {"type": "string", "enum": ["solve", "inequality", "simplify", "derivative", "integral", "definite", "limit", "compute", "none"]},
        "given": {"type": "string"}, "result": {"type": "string"}, "variable": {"type": "string"}, "from": {"type": "string"}, "to": {"type": "string"}},
        "required": ["kind", "given", "result"]}},
    "required": ["problem", "work", "answer", "check"]}}}, "required": ["problems"]}
SOLVE = "You solve math and physics problems carefully. Work step by step in \"work\", then put only the final answer in \"answer\", with math in LaTeX between dollar signs. Reply with JSON only."
SOLVE_SCHEMA = {"type": "object", "properties": {"work": {"type": "string"}, "answer": {"type": "string"}}, "required": ["work", "answer"]}


@lru_cache(maxsize=2)
def _commands(ws: Path) -> frozenset[str]:
    """Every LaTeX command the lessons use: known to build."""
    out: set[str] = set()
    for p in (ws / "database").rglob("*.txt"):
        out |= set(re.findall(r"\\[A-Za-z]+", p.read_text(encoding="utf-8", errors="ignore")))
    return frozenset(out)


def clean(text: str, ws: Path) -> str | None:
    """Model text made safe for a worksheet, or None when it can't be."""
    t = re.sub(r"\\\((.+?)\\\)", r"$\1$", str(text).replace("\r", ""), flags=re.S)
    t = re.sub(r"\\\[(.+?)\\\]", r"$$\1$$", t, flags=re.S)
    t = re.sub(r"^\s*(?:problem\s*)?\d{1,2}[.)]\s+", "", t.strip(), flags=re.I)
    t = re.sub(r"\n{2,}", "\n", t)
    bare = t.replace(r"\$", "")
    if not t or bare.count("$") % 2 or len(t) > 1500 or re.search(r"(?mi)^\s*(?:answer key|\[)", t) or "```" in t:
        return None
    if re.search(r"(?<!\\)[#%&]", bare):
        t = re.sub(r"(?<!\\)([#%&])", r"\\\1", t)
    for m in mathcheck.math_in(t):
        if m.replace(r"\{", "").replace(r"\}", "").count("{") != m.replace(r"\{", "").replace(r"\}", "").count("}") or "\n\n" in m:
            return None
    outside = re.sub(r"\$\$.+?\$\$|\$[^$]+\$", "", bare, flags=re.S)
    if re.search(r"[_^\\]", outside.replace(r"\%", "").replace(r"\&", "").replace(r"\#", "")):
        return None
    return t if set(re.findall(r"\\[A-Za-z]+", t)) <= _commands(ws) else None


def _linked(problem: str, given: str) -> bool:
    """Is the math that was checked the math on the page?"""
    sq = lambda s: re.sub(r"\s|\\left|\\right|\\,|\{|\}", "", s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")).strip(".,")  # noqa: E731
    g = sq(given)
    return len(g) >= 3 and any(g in sq(m) for m in mathcheck.math_in(problem))


_DOES = r"\b(?:factor|expand|simplif|evaluat|add|subtract|multiply|divide|comput|calculat|reduce|combine|perform|find the (?:sum|difference|product|quotient|value))"


def prove(text: str, ans: str) -> bool | None:
    """Does the answer follow from the math in the problem's own words? None: this can't tell.

    Only the page is used, not what the model says the problem is about."""
    low = text.lower()
    ms = [m for m in mathcheck.math_in(text) if len(re.sub(r"[\s{}\\]", "", m)) > 2]
    a = ans.replace("$", "") if re.search(r"no (?:real )?solution", ans, re.I) else re.sub(rf"^\s*{grading._NAME}\s*=", "", grading._maths(ans))
    if not ms or re.search(r"(?m)^\s*\(b\)|\bdomain\b|\brange\b|\bgraph|\bsecond derivative|\bat \$?x|\binterval \$|\bsystem\b", low):
        return None
    m, more = ms[0], ms[1:]
    try:
        sides, ops = mathcheck.chain(m) if re.search(r"[=<>]|\\(?:le|ge|leq|geq|lt|gt)(?![a-z])", m) else ([mathcheck.expr(m)], [])
    except (mathcheck.NotMath, TypeError, ValueError):
        named = re.match(r"\s*[a-z]\s*\(\s*([a-z])\s*\)\s*=", m)  # f(x) = …
        if not named:
            return None
        sides, ops = [], ["="]
    named = re.match(r"\s*[a-z]\s*\(\s*([a-z])\s*\)\s*=(.*)$", m, re.S)
    if named:
        body, var = named.group(2), named.group(1)
        if "inverse" in low or re.search(r"\^\s*\{?\s*-\s*1\s*\}?\s*\(", low):  # "find f^{-1}(x)"
            dom = next((x for x in more if re.match(rf"\s*{var}\s*(?:\\[gl]eq?|[<>])", x)), "")
            return mathcheck.verify("inverse", body, a, var, re.sub(rf"^\s*{var}\s*", "", dom))
        if re.search(r"\bderivative\b|\bdifferentiate\b", low) and not more:
            return mathcheck.verify("derivative", body, a, var)
        return None
    if more:
        return None
    free = {str(v) for x in sides for v in x.free_symbols}
    if ops and len(free) == 1:
        return mathcheck.verify("solve" if ops == ["="] else "inequality", m, a, free.pop()) if re.search(r"\bsolve\b|\bfind\b|\bwhat\b", low) else None
    if ops or not re.search(_DOES, low):
        return None
    if "factor" in low and "(" not in ans or grading._squash(m) == grading._squash(ans):
        return None  # equal, but not what was asked
    ok = mathcheck.verify("simplify", m, a)
    return None if ok and grading._form(text, grading.show(a), a, grading.show(a)) else ok


_TOLD = re.compile(r"(?:(?<=[.?!$)\]:;])|^|\n)[\s*(\[]*(?:the )?(?:final answers?|answers?|solutions?|ans|key)\s*\**\s*(?::|=|\bis\b)", re.I)  # a label that starts a sentence


def question(text: str, ans: str) -> str | None:
    """The problem without an answer the model wrote into it; None when the answer still shows."""
    m = _TOLD.search(text)
    text = text[: m.start()].rstrip(" *([-–—\n") if m else text
    a = grading._squash(ans)
    shows = len(a) >= 5 and a in grading._squash(text) or len(a) >= 3 and any(grading._squash(m) == a for m in mathcheck.math_in(text))
    return text if len(text) >= 8 and text.replace(r"\$", "").count("$") % 2 == 0 and not shows else None


def check(d: dict, ws: Path, model: Model) -> Q | None:
    """One written problem as a question: ``src`` is "model" when exact math confirmed it, "model?" when only a second solve did."""
    text, key, ans = clean(d.get("problem", ""), ws), clean(d.get("work", ""), ws), clean(_dollars(d.get("answer", "")), ws)
    text = question(text, ans) if text and ans else None
    if not text or not ans or re.search(r"\b(?:figure|graph|diagram|picture|table) (?:shown|below|above)\b", text, re.I):
        return None
    q = Q(text, f"{key} **Answer:** {ans}" if key else f"**Answer:** {ans}", src="model")
    proved = prove(text, ans)
    if proved is not None:
        return q if proved else None
    c = d.get("check") if isinstance(d.get("check"), dict) else {}
    kind, given, result = str(c.get("kind", "none")), str(c.get("given", "")).strip("$ "), str(c.get("result", "")).strip("$ ")
    ok = mathcheck.verify(kind, given, result, str(c.get("variable") or "x"), str(c.get("to" if kind == "limit" else "from") or ""), str(c.get("to") or ""))
    agrees = grading.mark(text, f"**Answer:** {ans}", result)[0]
    if ok and kind != "compute" and agrees == grading.RIGHT and _linked(text, given):
        return q
    if ok and agrees == grading.WRONG:
        return None
    try:
        again = model.ask(SOLVE, text, SOLVE_SCHEMA, temperature=.4, limit=900)
    except ModelError:
        return None
    if grading.mark(text, f"**Answer:** {ans}", str(again.get("answer", "")).replace("$", ""))[0] != grading.RIGHT:
        return None
    q.src = "model?"
    return q


def _dollars(s: str) -> str:
    s = str(s).strip()
    return s if "$" in s or not re.search(r"[\\^_=<>]|^-?[\d./]+$|^[(\[].*[)\]]$", s) else f"${s}$"


class Writer:
    """``papers.Picker``'s writer: asks for a few at a time, keeps those that check out."""

    def __init__(self, ctx, cat, get):
        self.ctx, self.cat, self.get = ctx, cat, get
        self.model: Model | None = None
        self.failed = False

    def ready(self) -> bool:
        if not self.failed and self.model is None:
            self.model = self.get()
            self.failed = self.model is None
        return not self.failed

    def __call__(self, part: Part, n: int) -> list[Q]:
        out: list[Q] = []
        if not self.ready():
            return out
        topics = part.topics or list(drills.BY_ID[part.drill].topics[:1]) if part.drill or part.topics else []
        tries = 0
        while len(out) < n and tries < 2 + n // 2 and not self.ctx.stopped():
            t = topics[tries % len(topics)] if topics else ""
            tries += 1
            self.ctx.say(f"Writing problems{' on ' + papers.title_of(self.cat, t) if t else ''} ({len(out)} of {n})…")
            try:
                got = self.model.ask(WRITE, self._ask(part, t, min(4, n - len(out)), [q.text for q in out]), WRITE_SCHEMA, temperature=.6, limit=2600)
                for d in got.get("problems") or []:
                    q = check(d, self.ctx.ws, self.model) if isinstance(d, dict) and len(out) < n else None
                    if q and all(papers.Seen.core(q.text) != papers.Seen.core(x.text) for x in out):
                        q.topic = t
                        out.append(q)
            except ModelError:
                break
        return out

    def _ask(self, part: Part, tid: str, n: int, have: list[str]) -> str:
        le = bank.lesson(self.cat, tid) if tid else None
        its = [i for i in bank.items(self.cat, tid) if not i.figure] if tid else []
        its = [i for i in its if i.word] + [i for i in its if not i.word] if part.word else its
        if part.level:
            its.sort(key=lambda i: abs(i.level - part.level))
        return "\n\n".join(x for x in [
            f"Write {n} new problem{'s' if n > 1 else ''} on: {papers.title_of(self.cat, tid)}." if tid else f"Write {n} new problem{'s' if n > 1 else ''}.",
            "They should be word problems." if part.word else "",
            {1: "Make them easier than the examples.", 3: "Make them harder than the examples: more steps, or two ideas at once."}.get(part.level, ""),
            f"What the tutor asked for: {part.style}" if part.style else "",
            "What the lesson teaches:\n" + re.sub(r"\n{2,}", "\n", papers.BLOCK.sub("", le.idea))[:1400] if le else "",
            "Examples of the kind of problem (don't copy them):\n" + "\n".join(json.dumps({"problem": re.sub(r"\s+", " ", i.text)[:260], "answer": grading.final(i.key)[0][:120]}, ensure_ascii=False) for i in its[:3]) if its else "",
            "Already on the page, so write different ones:\n" + "\n".join(f"- {re.sub(chr(10), ' ', h)[:120]}" for h in have[-6:]) if have else "",
        ] if x)


# --------------------------------------------------------------------------- prose and photos
PROSE = """You help a private tutor. Write what they ask for, plainly and briefly, ready to use. Use only the facts you're given about the student: never invent scores, events or dates.
Math goes in LaTeX between dollar signs."""


def write(ctx, cat, s: dict, text: str, model: Model) -> str:
    f = Finder(cat, s, ctx.ws)
    sh = f.sheet(ctx.date or ctx.now.date().isoformat())
    facts = [f"Student: {s['name']}, {maps.subject_label(s)}", f"Today: {ctx.now:%A, %B} {ctx.now.day}",
             "Today's topics: " + ", ".join(papers.title_of(cat, t) for t in sh.ids) if sh and sh.ids else "",
             "Next session: " + ", ".join(papers.title_of(cat, t) for t in f.queue) if f.queue else "",
             "Strengths: " + "; ".join(s.get("strengths") or []) if s.get("strengths") else "", "Weaknesses: " + "; ".join(s.get("weaknesses") or []) if s.get("weaknesses") else ""]
    return model.chat(PROSE, "\n".join(x for x in facts if x) + f"\n\nThe tutor's message: {ctx.text.strip()}\n\nWrite: {text}", temperature=.3, limit=900)


PHOTO = """You read a student's handwritten answers from photos of their work. Reply with JSON only.
For each numbered problem give the final answer exactly as the student wrote it, even when it's wrong: never correct it. Type math plainly (x = 3/4, sqrt(2), x^2). Use "?" when you can't read it and "skipped" when it's blank."""
PHOTO_SCHEMA = {"type": "object", "properties": {"answers": {"type": "array", "items": {"type": "object", "properties": {"number": {"type": "integer"}, "answer": {"type": "string"}},
                                                                                       "required": ["number", "answer"]}}}, "required": ["answers"]}
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".heif"}


def _picture(p: Path) -> str | None:
    if p.suffix.lower() in (".heic", ".heif"):  # iPhone photos: macOS converts them
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "p.jpg"
            try:
                subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "2000", str(p), "--out", str(out)], check=True, capture_output=True, timeout=30)
                return base64.b64encode(out.read_bytes()).decode()
            except (OSError, subprocess.SubprocessError):
                return None
    return base64.b64encode(p.read_bytes()).decode()


def read_photos(ctx, qs: list[Q], model: Model) -> str:
    """A photo's answers as typed text, one per line, for the tutor to look over before grading."""
    pics = [x for a in ctx.pictures if (x := _picture(ctx.ws / a))]
    if not pics:
        raise ModelError("I couldn't open the photo.")
    ctx.say("Reading the photo…")
    ask = f"The eval has {len(qs)} problems:\n" + "\n".join(f"{i}. " + re.sub(r"\s+", " ", papers.BLOCK.sub("[picture]", q.text))[:140] for i, q in enumerate(qs, 1))
    got = model.ask(PHOTO, ask, PHOTO_SCHEMA, limit=1200, images=pics)
    by = {a["number"]: re.sub(r"\s+", " ", str(a["answer"])).strip() for a in got["answers"] if isinstance(a, dict) and isinstance(a.get("number"), int)}
    if not by:
        raise ModelError("I couldn't read any answers in the photo.")
    return "\n".join(f"{i}. {by.get(i, 'skipped')}" for i in range(1, len(qs) + 1))
