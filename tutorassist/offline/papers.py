"""Guided worksheets, evals and homework made on this computer, from checked material only.

``bank`` has the lesson database's problems with their worked answers and ``drills`` makes quick
practice with exact answers. This module picks from both, lays a paper out as Worksheet Studio
text the way the agent does, and edits a paper that's already there (either of them may have
written it). Nothing here writes mathematics of its own.
"""
from __future__ import annotations

import datetime as dt
import random
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from .. import maps
from ..studio import worksheet_gen as wg
from . import bank, drills
from .bank import BLOCK, TABLE

KINDS = ("Guided", "Eval", "Homework")
NAME = {"Guided": "guided worksheet", "Eval": "eval", "Homework": "homework"}
SETTINGS = {"Guided": "[settings density: normal, spacing: compact, part-spacing: standard]",
            "Eval": "[settings density: normal, spacing: large]",
            "Homework": "[settings density: normal, spacing: compact, part-spacing: compact]"}
LEVEL = {1: "easier", 3: "harder"}


@dataclass
class Q:
    """One numbered problem."""
    text: str
    key: str
    layout: str = ""     # "" or the tag it sits under, like "[grid 4, space: compact]"
    star: bool = False
    src: str = ""        # bank item id, "drill:<id>", "model", or "" when it was already on the page
    topic: str = ""

    @property
    def level(self) -> int:
        return 2


@dataclass
class Paper:
    head: list[str]                    # title, subtitle, settings
    qs: list[Q] = field(default_factory=list)

    @classmethod
    def load(cls, text: str) -> "Paper":
        d = wg.parse_worksheet(text)
        head = []
        for ln in text.splitlines():
            if head and (wg.PROBLEM_RE.match(ln) or wg.LAYOUT_OPEN_RE.match(ln)):
                break
            if ln.strip():
                head.append(ln.rstrip())
        keys = {a["num"]: _body(a["lines"]) for a in d["answers"]}
        qs = []
        for p in d["problems"]:
            lay = p.get("layout")
            tag = ""
            if lay:
                opts = ("" if lay["boxed"] else ", plain") + (f", space: {lay['space']}" if lay["space"] else "") + ("" if lay["rule"] else ", norule")
                tag = f"[{lay['kind']} {lay['n']}{opts}]"
            qs.append(Q(_body(p["lines"]), keys.get(p["num"], ""), tag, p["star"]))
        return cls(head, qs)

    def dump(self) -> str:
        out = [*self.head, ""]
        tag = ""
        for i, q in enumerate(self.qs, 1):
            if q.layout != tag:
                if tag:
                    out += [f"[/{tag[1:].split()[0]}]", ""]
                if q.layout:
                    out.append(q.layout)
                tag = q.layout
            mark = "*" if q.star else ""
            out.append(f"{mark}{i}. {q.text}" if tag else f"{mark}Problem {i}. {q.text}\n")
        if tag:
            out += [f"[/{tag[1:].split()[0]}]", ""]
        out.append("\nAnswer Key")
        out += [f"{i}. {_indent(q.key)}" for i, q in enumerate(self.qs, 1) if q.key]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def _body(lines: list[str]) -> str:
    return "\n".join(lines).strip("\n").rstrip()


def _indent(key: str) -> str:
    """Later lines of an answer sit under it: an answer's own "2." must not start a new entry."""
    out = []
    block = False
    for i, ln in enumerate(key.splitlines()):
        opens = bool(re.match(r"^\s*\[(?:graph3d|graph|figure|diagram|solid|3d|box)\b", ln))
        if i and not block and not opens and ln.strip() and not ln.startswith((" ", "|", "- ", "(")):
            ln = "  " + ln
        block = (block or opens) and not re.match(r"^\s*\[/", ln)
        out.append(ln)
    return "\n".join(out)


# --------------------------------------------------------------------------- what this student has seen
def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9+\-*/^=<>|]", "", t.lower().replace("\\dfrac", "\\frac").replace("\\left", "").replace("\\right", ""))


class Seen:
    """Problems this student has already had, so a new paper doesn't repeat them."""

    def __init__(self, ws: Path, student: str, skip: Path | None = None):
        texts = []
        for f in sorted((ws / ".work" / "sources").glob(f"*/{student}_*.txt")):
            if skip and f == skip:
                continue
            try:
                texts.append(_norm(re.split(r"\n\s*Answer Key\s*\n", f.read_text(encoding="utf-8"))[0]))
            except (OSError, UnicodeDecodeError):
                continue
        self.text = "\x00".join(texts)
        self.now: set[str] = set()

    @staticmethod
    def core(text: str) -> str:
        """What makes a problem itself: its math, or its words when it has little."""
        t = TABLE.sub("", BLOCK.sub("", text))
        ms = [m for m in re.findall(r"\$([^$]+)\$", t) if len(m) > 5]
        c = _norm(max(ms, key=len)) if ms else ""
        return c if len(c) >= 9 else _norm(t)[:70]

    def __contains__(self, text: str) -> bool:
        c = self.core(text)
        return c in self.now or len(c) >= 6 and c in self.text

    def add(self, text: str) -> None:
        self.now.add(self.core(text))


# --------------------------------------------------------------------------- picking problems
@dataclass
class Part:
    """A slice of a paper: so many problems on some topics, or of one drill."""
    topics: list[str] = field(default_factory=list)
    drill: str = ""
    n: int = 0                  # 0: a fair share of what's left
    level: int = 0              # 0 any, 1 easier, 3 harder
    word: bool = False          # word problems
    label: str = ""             # how the tutor put it
    style: str = ""             # a kind of problem only the local model can write ("about baseball")


class Picker:
    def __init__(self, cat, seen: Seen, rng: random.Random, writer=None):
        self.cat, self.seen, self.rng, self.writer = cat, seen, rng, writer
        self.level: dict[str, int] = {}   # source id → how hard it is
        self.repeats = 0
        self.written = 0           # by the local model
        self.unchecked = 0         # of those, how many no exact check could confirm

    def _pool(self, tid: str, part: Part) -> list[bank.Item]:
        its = [i for i in bank.items(self.cat, tid) if not part.word or i.word]
        if part.level:
            want = [i for i in its if i.level == part.level]
            its = want + sorted((i for i in its if i.level != part.level), key=lambda i: abs(i.level - part.level))
        else:
            self.rng.shuffle(its)
            its.sort(key=lambda i: i.example)  # practice first: an example may have been worked in front of them
        return its

    def bank(self, part: Part, n: int, *, fresh: bool = True) -> list[Q]:
        """n problems, taking turns between the topics."""
        pools = {t: [i for i in self._pool(t, part) if not fresh or i.text not in self.seen] for t in part.topics}
        out: list[tuple[int, Q]] = []
        while len(out) < n and any(pools.values()):
            for t in part.topics:
                if len(out) >= n:
                    break
                while pools[t]:
                    i = pools[t].pop(0)
                    if i.text in self.seen and fresh:
                        continue
                    self.seen.add(i.text)
                    self.level[i.id] = i.level
                    out.append((i.level, Q(i.text, i.key, src=i.id, topic=t)))
                    break
        return [q for _, q in out]

    def drill(self, d: drills.Drill, n: int, level: int = 0) -> list[Q]:
        got = []
        for text, key in drills.take(d, n * 2 + 6, self.rng, level or 2):
            if text not in self.seen and len(got) < n:
                self.seen.add(text)
                got.append(Q(_tagged(d, text), key, f"[grid {min(d.cols, 4)}, space: compact]", src=f"drill:{d.id}", topic=(d.topics or ("",))[0]))
        return got

    def _written(self, part: Part, n: int) -> list[Q]:
        out = []
        for q in self.writer(part, n) if self.writer and n > 0 else []:
            if q.text not in self.seen:
                self.seen.add(q.text)
                out.append(q)
                self.written += 1
                self.unchecked += q.src != "model"
        return out

    def take(self, part: Part, n: int) -> list[Q]:
        if part.style:  # asked for in a way the lessons don't have: the model writes them, lessons fill in
            qs = self._written(part, n)
            return qs + (self.take(replace(part, style=""), n - len(qs)) if len(qs) < n and (part.topics or part.drill) else [])
        if part.drill:
            return self.drill(drills.BY_ID[part.drill], n, part.level)
        qs = self.bank(part, n)
        if len(qs) < n and not part.word:  # more of the same skill, from the generators
            ds = [d for t in part.topics for d in drills.for_topic(t)]
            for k, d in enumerate(ds):
                share = (n - len(qs) + len(ds) - k - 1) // (len(ds) - k)
                for q in self.drill(d, share, part.level):
                    q.text = f"{_lead(d)} {q.text}" if not q.text.startswith(_lead(d)[:5]) and _lead(d) else q.text
                    qs.append(q)
        qs += self._written(part, n - len(qs))
        if len(qs) < n:
            more = self.bank(part, n - len(qs), fresh=False)
            self.repeats += len(more)
            qs += more
        return qs


def _lead(d: drills.Drill) -> str:
    return "" if d.lead.startswith("Compute") else d.lead


def _tagged(d: drills.Drill, text: str) -> str:
    """'Solve: $3x = 12$', the way a grid cell reads."""
    first = d.lead.split(".")[0].rstrip(":")
    if first in ("Compute", "Evaluate") and d.id not in ("evaluate", "function-values", "log"):
        return text
    if first == "Find":
        return f"Find {text}"
    return f"{first}: {text}"


def share(parts: list[Part], total: int) -> list[int]:
    """How many problems each part gets."""
    fixed = sum(p.n for p in parts)
    free = [p for p in parts if not p.n]
    left = max(0, total - fixed)
    base, extra = divmod(left, len(free)) if free else (0, 0)
    out, k = [], 0
    for p in parts:
        if p.n:
            out.append(p.n)
        else:
            out.append(max(1, base + (k < extra)))
            k += 1
    return out


# --------------------------------------------------------------------------- headings
def title_of(cat, tid: str) -> str:
    return cat.topics[tid].title if tid in cat.topics else tid


def theme(cat, topics: list[str], label: str = "") -> str:
    ts = list(dict.fromkeys(t for t in topics if t in cat.topics))
    if not ts:
        return label or "Practice"
    if len(ts) == 1:
        return title_of(cat, ts[0])
    names = [title_of(cat, t) for t in ts]
    if len(ts) <= 3 and len(", ".join(names)) <= 64:
        return ", ".join(names[:-1]) + " and " + names[-1]
    units = list(dict.fromkeys(u["title"] for t in ts for u in cat.maps[cat.topics[t].home].units if t in u["topics"]))
    if len(units) == 1:
        return units[0]
    if len(units) == 2 and len(units[0] + units[1]) <= 64:
        return f"{units[0]}; {units[1]}"
    return f"{units[0]} and Review" if len(units) <= 6 else "Mixed Review"


def _cite(cat, tid: str, book: str | None) -> tuple[str, str]:
    """(book key, '§7-4') of the section that teaches a topic."""
    secs = cat.sections_for(tid)
    s = next((x for k, x in secs if k == book), None) or (secs[0][1] if secs else None)
    if not s:
        return "", ""
    key, _, rest = s["cite"].partition(" ")
    return key, rest


def _date(day: str) -> str:
    d = dt.date.fromisoformat(day)
    return f"{d:%B} {d.day}, {d.year}"


def head(cat, kind: str, student: dict, day: str, topics: list[str], subject: str, label: str = "") -> list[str]:
    book = (student.get("textbook") or "").split()
    cites: dict[str, list[str]] = {}
    for t in dict.fromkeys(topics):
        k, c = _cite(cat, t, book[0] if book else None)
        if c and c not in cites.setdefault(k, []):
            cites[k].append(c)
    named = [f"{cat.books[k].get('title', k)} {', '.join(v[:4])}" for k, v in cites.items() if v and k in cat.books][:2] if len(topics) <= 6 else []
    what = {"Guided": "Guided Worksheet", "Eval": "Eval", "Homework": "Homework"}[kind]
    return [f"{student['name']} — {what}: {theme(cat, topics, label)}", " · ".join([subject, *named, _date(day)]), SETTINGS[kind]]


# --------------------------------------------------------------------------- papers
def count_for(minutes: int | None) -> int:
    """An eval has one question for every ten minutes, and at least three."""
    return max(3, int((minutes or 60) / 10 + .5))


def topics_for(minutes: int | None) -> int:
    return max(1, (minutes or 60) // 20)


def problems(parts: list[Part], total: int, pick: Picker) -> list[Q]:
    """Eval and homework questions. Drills first, then by topic, easier before harder."""
    out: list[Q] = []
    for p, n in sorted(zip(parts, share(parts, total)), key=lambda x: not x[0].drill):
        qs = pick.take(p, n)
        order = {t: k for k, t in enumerate(p.topics)}
        out += qs if p.drill else sorted(qs, key=lambda q: (bool(q.layout), order.get(q.topic, 99), pick.level.get(q.src, 2)))
    return out


def guided_block(cat, tid: str, book: str | None, pick: Picker, *, examples: int = 2, practice: int = 3, level: int = 0) -> Q | None:
    """One topic of a guided worksheet: key idea, worked examples, then practice."""
    le = bank.lesson(cat, tid)
    if not le:
        return None
    _, cite = _cite(cat, tid, book)
    lines = [f"**{(cite + ' ') if cite else ''}{title_of(cat, tid)}**", "", "[box: Key idea]", le.idea, "[/box]", ""]
    for r in le.rules[:1]:
        lines += [r, ""]
    exs = [e for e in le.examples]
    if level == 3:
        exs = exs[-examples:]
    elif len(exs) > examples:
        exs = [exs[0], *exs[len(exs) - examples + 1:]] if examples > 1 else exs[:1]
    for n, (body, _) in enumerate(exs):
        lines += [re.sub(r"^\*\*Example [A-Z]", f"**Example {chr(65 + n)}", body), ""]
    part = Part([tid], level=level)
    its = [i for i in pick._pool(tid, part) if not i.example and i.text not in pick.seen]
    if not level:  # an easy one, a middle one, a hard one
        by = {k: [i for i in its if i.level == k] for k in (1, 2, 3)}
        its = [x for row in zip(*[by[k] + [None] * 8 for k in (1, 2, 3)]) for x in row if x]
    its = sorted(its[:practice], key=lambda i: i.level)
    extra = pick.take(part, practice - len(its)) if len(its) < practice else []
    qs = [(i.text, i.key) for i in its] + [(q.text, q.key) for q in extra]
    for t, _ in qs:
        pick.seen.add(t)
    lines.append("**Now you try.**")
    lines += [f"({chr(97 + n)}) {t}" for n, (t, _) in enumerate(qs)]
    key = "\n".join(f"({chr(97 + n)}) {_indent(k)}" for n, (_, k) in enumerate(qs))
    return Q("\n".join(lines).strip(), key, src="lesson", topic=tid)


def formulas(cat, topics: list[str]) -> Q | None:
    """A page of the equations these topics use, taken from their key ideas."""
    rows = []
    for t in topics:
        le = bank.lesson(cat, t)
        if not le:
            continue
        eqs = [e.strip() for e in re.findall(r"\$\$(.+?)\$\$", le.idea, re.S) if "=" in e and len(e) < 170 and "\\begin{cases}" not in e]
        eqs += [e for e in re.findall(r"(?<!\$)\$([^$\n]{5,90})\$(?!\$)", le.idea) if re.match(r"^(?:[A-Za-z](?:_\{?[^=\s]{1,10}\}?)?|\\[a-zA-Z]+(?:_\{?[^=\s]{1,10}\}?)?|[A-Za-z]\([a-z]\)|S_\{?n\}?|\([^)]*\)\^2)\s*=\s*[^=\d\s]", e)]
        eqs = list(dict.fromkeys(re.sub(r"\s+", " ", e) for e in eqs))[:4]
        if eqs:
            rows.append(f"- **{title_of(cat, t)}:** " + ", $\\ $ ".join(f"${e}$" for e in eqs))
    if not rows:
        return None
    return Q("**Equations for this section**\n\n[box: Equations]\n" + "\n".join(rows) + "\n[/box]", "", src="lesson")


def guided(cat, student: dict, day: str, topics: list[str], subject: str, pick: Picker, *, minutes: int | None = None, first: str = "",
           level: int = 0, practice: int = 3) -> Paper:
    book = (student.get("textbook") or "").split()
    roomy = (minutes or 60) / max(1, len(topics)) >= 28
    p = Paper(head(cat, "Guided", student, day, topics, subject))
    if first == "equations":
        q = formulas(cat, topics)
        if q:
            p.qs.append(q)
    for t in topics:
        q = guided_block(cat, t, book[0] if book else None, pick, examples=3 if roomy else 2, practice=practice, level=level)
        if q:
            p.qs.append(q)
    return p


def closest(cat, text: str, topics: list[str]) -> str | None:
    """The topic whose lesson a problem on the page looks most like."""
    words = lambda t: set(re.findall(r"\\[a-z]+|[a-z]{4,}", re.sub(r"\\(?:left|right|dfrac|frac|text|displaystyle|quad)\b", " ", t.lower())))  # noqa: E731
    q = words(text)
    best: tuple[float, str] | None = None
    for t in topics:
        for i in bank.items(cat, t):
            w = words(i.text)
            s = len(q & w) / max(3, len(q | w))
            if best is None or s > best[0]:
                best = (s, t)
    return best[1] if best and best[0] >= .12 else (topics[0] if len(topics) == 1 else None)


def like(cat, q: Q, topics: list[str]) -> Part | None:
    """What "another one like problem 8" asks for: its drill if the page's math is one, else its topic."""
    d = drill_like(q.text)
    if d:
        return Part(drill=d.id, label=d.name)
    t = closest(cat, q.text, topics)
    return Part([t], label=title_of(cat, t)) if t else None


_SHAPE = {}


def _shape(t: str) -> str:
    """A problem with its numbers taken out."""
    t = re.sub(r"^[A-Z][^$]*?[:.]?\s*(?=\$)", "", t.strip()).rstrip(". ")
    t = re.sub(r"\\left|\\right|\\[,; ]|\s", "", t).replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    return re.sub(r"[a-z](?![a-z])", "v", re.sub(r"\d+(?:\.\d+)?", "0", re.sub(r"(?<=\{)0(?=\})", "0", t)))


def drill_like(text: str) -> drills.Drill | None:
    if BLOCK.search(text) or len(text) > 160:
        return None
    if not _SHAPE:
        rng = random.Random(11)
        for d in drills.DRILLS:
            for lv in (1, 2, 3):
                for t, _ in drills.take(d, 60, rng, lv):
                    _SHAPE.setdefault((_shape(t), "." in t), d.id)
    lead = text.split("$")[0].strip().lower()
    if len(re.findall(r"[a-z]{3,}", lead)) > 8:
        return None
    hit = _SHAPE.get((_shape(text), "." in "".join(re.findall(r"\$([^$]*)\$", text))))
    return drills.BY_ID[hit] if hit else None
