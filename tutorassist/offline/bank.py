"""Checked problems, ready to put on a worksheet: every practice part and worked example of
the lesson database, cut out so it stands on its own.

A lesson's practice part leans on its surroundings: the instruction line above part (a)
("Factor each polynomial completely"), a constant ("Use $g = 9.8$ m/s²"), a graph shared by
three parts, or an earlier part ("your equation from (c)"). ``items()`` puts the first three
back into each question and leaves out the parts that need an earlier one.
``bank_fixes.json`` holds the wording the rules can't get right.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .. import maps
from ..maps import Catalog

BLOCK = re.compile(r"^\s*\[(graph3d|graph|figure|diagram|solid|3d)\]\s*$.*?^\s*\[/\1\]\s*$", re.M | re.S | re.I)
TABLE = re.compile(r"(?:^\|.*\|[ \t]*\n?)+", re.M)
LETTERS = "abcdefghij"
# Words a question can start with (after an optional bold label) and be a question already.
ASKS = (r"find|solve|factor|simplify|evaluate|write|graph|determine|tell|give|state|use|explain|show|identify|compute|sketch|draw|classify|name|"
        r"convert|prove|complete|express|rewrite|multiply|divide|add|subtract|expand|describe|decide|estimate|calculate|compare|order|round|list|verify|"
        r"differentiate|integrate|set up|which|what|how|why|translate|interpret|predict|make|plot|construct|locate|sort|match|test|check|justify|"
        r"approximate|maximize|minimize|derive|illustrate|model|represent|choose|confirm|apply|eliminate|perform|decompose|condense|combine|"
        r"rationalize|reduce|distribute|split|build|copy|label|fill|state|say|is|are|does|do|can|could|will|would|did|has|have|true or false|by how|at what|in what|"
        r"for what|for which|to what|on what|about how|from what|place|assign|count|circle|underline|put|read|repeat|start|begin|outline|discuss|design|"
        r"criticize|correct|spot|negate|restate|resolve|arrange|supply|insert|look for|bound|parametrize|reflect|rotate|translate|dilate|double|raise|square|take|let|suppose|if")


@dataclass(frozen=True)
class Item:
    id: str                  # A1.5.4#a (a practice part), A1.5.4#A (worked example A)
    topic: str
    text: str                # the whole question, Worksheet Studio text
    key: str                 # its worked answer
    level: int               # 1 easy … 3 hard, by place in the lesson
    figure: bool = False
    word: bool = False       # a word problem

    @property
    def example(self) -> bool:
        return self.id.rsplit("#", 1)[1].isupper()


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    subtitle: str
    vocabulary: str
    idea: str                # the key-idea box's text
    rules: tuple[str, ...]   # whole [box gold: …] blocks
    mistakes: str
    examples: tuple[tuple[str, str], ...]  # (heading line and body, letter)
    items: tuple[Item, ...]


# --------------------------------------------------------------------------- lesson text → pieces
def _split_parts(text: str) -> list[tuple[str, str]]:
    """(a) … (b) … → [(letter, text)], taking letters only in order (so an "(i)" inside stays put)."""
    out: list[tuple[str, int, int]] = []
    want = 0
    for m in re.finditer(r"(?m)^[ \t]*(?:\d+\.\s*)?\(([a-j])\)[ \t]+", text):
        if want < len(LETTERS) and m.group(1) == LETTERS[want]:
            out.append((m.group(1), m.start(), m.end()))
            want += 1
    return [(c, text[e: out[i + 1][1] if i + 1 < len(out) else len(text)].strip("\n ")) for i, (c, _, e) in enumerate(out)]


def _dedent(t: str) -> str:
    return re.sub(r"(?m)^  (?=\S)", "", t)


def _scope(s: str) -> tuple[set[str] | None, str]:
    """Which parts a sentence is about ("For (a)–(c), …"), and the sentence without saying so."""
    rng = r"\(([a-j])\)(?:\s*[–-]\s*\(([a-j])\))?"
    many = rf"{rng}(?:(?:,\s*|\s*,?\s*and\s+){rng})*"
    hits = list(re.finditer(rf"(?:[Pp]arts?\s+)?{many}", s))
    if not hits:
        return None, s
    letters: set[str] = set()
    for h in hits:
        for a, b in re.findall(r"\(([a-j])\)(?:\s*[–-]\s*\(([a-j])\))?", h.group(0)):
            letters |= set(LETTERS[LETTERS.index(a): LETTERS.index(b or a) + 1])
    t = re.sub(rf"^(?:For|In)\s+(?:[Pp]arts?\s+)?{many}\s*,\s*", "", s)
    t = re.sub(rf"^[Pp]arts?\s+{many}\s*:\s*", "", t)
    t = re.sub(rf"\s+(?:for|in)\s+(?:[Pp]arts?\s+)?{many}", "", t)
    t = re.sub(rf"^[Pp]arts?\s+{many}\s+(?:use|refer to)\s+", "Use ", t)
    t = re.sub(rf"\b([Ss]olve|[Gg]raph|[Dd]ifferentiate|[Ee]valuate|Verify each identity)\s+{many}", r"\1", t)
    t = t.replace("Solve by", "Solve the equation by").replace("Solve using the", "Solve the equation using the").replace("Graph using", "Graph the function using")
    if re.search(r"\([a-j]\)", t):
        return letters, ""  # said some other way: too tangled to reuse
    return letters, t[:1].upper() + t[1:]


# A convention or a constant the answer depends on: it goes with every question.
NOTE = re.compile(r"^(?:Use \$[^$]*(?:=|\\approx)|Use the (?:density|system|68)|Use SI|Use radian|Use the margin|Use \$1/|Give exact|Give answers to|Give decimals|Give logs|Give factors|"
                  r"Give magnitudes|Give \$b\$|Give rates to|Give arguments|Give \$\\theta|Round|Assume|Let \$|Angles are|Positions|Velocities|Take |Counterclockwise|Ignore|All rotations|"
                  r"Strings|Springs|Surfaces|Tables are|Ramps|Objects roll|Treat|Earth:|Moon:|Sun:|Use counterclockwise|East |Figures are not|Write answers with|Write answers without|"
                  r"Give (?:every )?domains? and ranges?|Give (?:each |the )?(?:experimental )?probabilit|Give (?:a |the )?(?:parameter )?interval|Leave answers|Express answers|All variables|Use \$0|Write each answer in rectangular|Write every answer in|Work without a calculator|"
                  r"Write each answer in (?:standard|simplest|rectangular)|Write rates|In every part the lines|In each part the|Each (?:quadrilateral|solid|figure) named|Each solid)")
# Advice about showing work, or a pointer to what each part already says.
DROP = re.compile(r"as (?:directed|asked|instructed|indicated|needed)|^Work each part|^Show|^Explain (?:your|what)|^Respond|^Justify|^Check|^Name the (?!indet)|^Give a reason|asked for|^Draw a free|^Draw and label|"
                  r"^Complete each part|^Find what|^Use reasoning|^Use the figures|^Give every (?:requested|slope|rate)|^Label|^List the|^State your|^Plot every|^Order every|where (?:asked|needed)|"
                  r"^Count to|^Decide how many|^Identify the form|^Use coordinates|^Use grid|^Use the properties|^Use a calculator|^Work |^Reply|^Convert as|^Say whether|unless asked|^Sketch by hand|"
                  r"^Build the sample|^Write procedures|^Solve symbolically|^For a factor|^Choose a (?:strategy|positive)", re.I)


def _one(s: str) -> str:
    """'Solve each equation' → 'Solve the equation': it's about one question now."""
    s = re.sub(r",? or answer (?:the question|as directed)", "", s)
    s = re.sub(r"\b([Ee])ach of the\b", r"\1ach", s)
    s = re.sub(r",? unless (?:told otherwise|the (?:part|question|problem) (?:says|asks) (?:otherwise|for something else))", "", s)
    s = re.sub(r"\b(?:each|every) answer\b", "the answer", s)
    s = re.sub(r"\beach (?!(?:\w+ ){0,2}(?:extreme|points?|solution|endpoint|hole|vertex|angle|step|asymptote|value|one|series named)\b)", "the ", s)
    s = re.sub(r"\bEach\b", "The", s)
    s = re.sub(r"(?:,| and|;) (?:and )?check(?: your answers?| by [a-z]+| it| them)?(?=[.;,]|$)", "", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=1)
def _fixes() -> dict:
    f = Path(__file__).with_name("bank_fixes.json")
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _intro(intro: str) -> list[tuple[str, set[str] | None, str]]:
    """The line(s) above part (a) as [(kind, letters or None for all, text)]; kind: lead | note | shared."""
    blocks = [m.group(0).strip("\n") for m in BLOCK.finditer(intro)]
    rest = BLOCK.sub("\n", intro)
    blocks += [m.group(0).strip("\n") for m in TABLE.finditer(rest)]
    prose = re.sub(r"\s*\n\s*", " ", TABLE.sub("\n", rest)).strip()
    out: list[tuple[str, set[str] | None, str]] = []
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z$])", prose) if prose else []
    if blocks:  # a shared figure or table: everything said around it goes along
        letters: set[str] = set()
        keep = []
        for s in sents:
            sc, t = _scope(s)
            letters |= sc or set()
            if t and not DROP.search(t):
                keep.append(t)
        return [("shared", letters or None, "\n\n".join([" ".join(keep), *blocks]).strip())]
    for s in [x.strip() + ("" if x.strip()[-1:] in ".!?" else ".") for s in sents for x in re.split(r";\s+(?=[^;]*\([a-j]\))", s)]:
        sc, t = _scope(s)
        if not t and out and out[-1][0] == "lead" and out[-1][1] is None:
            continue  # "Solve each inequality; graph the solutions of (a) and (e)": the first half is enough
        if not t:
            out.append(("tangled", sc, s))
        elif NOTE.match(t):
            out.append(("note", sc, t))
        elif not DROP.search(t):
            out.append(("lead", sc, _one(t)))
    return out


def _bare(part: str) -> bool:
    """No question in it: an expression or a pair of facts waiting for the instruction above it."""
    t = BLOCK.sub(" ", TABLE.sub(" ", part))
    t = re.sub(r"\([^()$]*\)", " ", re.sub(r"\$[^$]*\$", " x ", t.replace(r"\$", "")))
    if len(re.findall(r"[A-Za-z]{2,}", t)) >= 9 and re.search(r"\b(?:find|give|explain|write|state|resolve|determine|tell|decide|show|describe|what|how|which|why)\b", t, re.I):
        return False
    return not re.search(rf"(?:^|[.;:,!?—]\s*|\band\s+|\bthen\s+)(?:\*\*[^*]*\*\*[.:]?\s*)?(?:{ASKS})\b", t.strip(), re.I) and "?" not in t


def _asks(shared: str) -> bool:
    """Does the text around a shared figure say what to do with it, beyond "Use the graph"?"""
    t = re.sub(r"(?i)\buse the (?:graph|figure|table|number line)s?\b", "", TABLE.sub("", BLOCK.sub("", shared)))
    return not _bare(t)


REF = re.compile(r"\bparts?\s*\([a-j]\)|\b(?:in|from|of|with|using|for)\s+\([a-j]\)|\b(?:shown|given|table|graph|figure)\s+above\b|\bprevious part\b|\babove\b|\bExample [A-F]\b|\bKey ideas\b|\bSame\b", re.I)


def _leans(q: str) -> bool:
    """Does it need another part of the lesson ("Repeat (a)", "the figure above")?"""
    t = BLOCK.sub(" ", TABLE.sub(" ", q))
    return bool(REF.search(t) or re.search(r"(?<![\w)])\([a-h]\)", re.sub(r"\$[^$]*\$", " x ", t.replace(r"\$", ""))))


def _clean_refs(t: str) -> str:
    """Topic IDs mean something in the lesson database, not on a student's page."""
    t = re.sub(r"\s*\((?:see |from )?(?:[A-Z]{1,3}\d?\.\d+\.\d+(?:,\s*|\s+and\s+|;\s*)?)+\)", "", t)
    t = re.sub(r"\b(?:[A-Z]{1,3}\d?)\.\d+\.\d+ (?=[A-Z])", "", t)
    return re.sub(r"\b(?:from|in|of) (?:[A-Z]{1,3}\d?)\.\d+\.\d+\b", "from earlier", t)


def _word(t: str) -> bool:
    plain = re.sub(r"\$[^$]*\$", " ", BLOCK.sub(" ", TABLE.sub(" ", t)))
    return len(re.findall(r"[A-Za-z]{2,}", plain)) >= 22


def parse(path: Path) -> Lesson:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    tid = path.name.split("_", 1)[0]
    body, _, key = re.split(r"(\n\s*Answer Key\s*\n)", text, maxsplit=1)
    sec = re.split(r"(?m)^Section \d+\. \*\*[^*]+\*\*\s*$", body)
    ideas, examples, mistakes, practice = (sec + [""] * 5)[1:5]
    fixes = _fixes().get(tid, {})

    boxes = [(m.group(1), m.group(2).strip(), m.group(3).strip("\n"), m.group(0))
             for m in re.finditer(r"(?ms)^\[box ?(\w*): ?([^\]]*)\]\s*\n(.*?)^\[/box\]\s*$", ideas)]
    vocab = next((b for _, t, b, _ in boxes if t.lower().startswith("vocab")), "")
    idea = "\n".join(b for c, t, b, _ in boxes if not c and not t.lower().startswith("vocab"))
    rules = tuple(_clean_refs(w).strip() for c, _, _, w in boxes if c == "gold")
    bad = re.search(r"(?ms)^\[box ?\w*: ?[^\]]*\]\s*\n(.*?)^\[/box\]", mistakes)

    exs = []
    for m in re.finditer(r"(?ms)^\*\*Example ([A-Z])(?: \((.*?)\))?\.?\*\*(.*?)(?=^\*\*Example [A-Z]|\Z)", examples):
        exs.append((_clean_refs(m.group(0).strip()), m.group(1)))

    items: list[Item] = []
    parts = _split_parts(practice)
    start = re.search(r"(?m)^[ \t]*\(a\)[ \t]+", practice)
    intro = _intro(practice[: start.start()].strip() if start else "")
    keys = dict(_split_parts(key))
    for i, (c, part) in enumerate(parts):
        fx = fixes.get(c)
        if fx is False or not keys.get(c):
            continue
        mine = [(k, t) for k, sc, t in intro if sc is None or c in sc]
        if isinstance(fx, str):  # hand-written: {} stands for the part's own text
            q = fx.replace("{}", part)
        else:
            if any(k == "tangled" for k, _ in mine) and _bare(part):
                continue
            lead = " ".join(t for k, t in mine if k == "lead")
            if fixes.get("lead"):
                lead = fixes["lead="] if "lead=" in fixes and "=" in part else fixes["lead"]
            note = " ".join(re.sub(r",? unless told otherwise", "", t) for k, t in mine if k == "note" and _needed(t, part))
            note = fixes.get("note", note)
            shared = "\n\n".join(t for k, t in mine if k == "shared")
            if _leans(part):
                continue
            if _bare(part):
                if not lead and not (shared and _asks(shared)):
                    continue
                q = _join(lead, part) if lead else part
            else:
                q = part
            if shared:
                q = f"{shared}\n\n{q}"
            if note:
                q = _append(q, note)
        level = 1 if i < len(parts) / 3 else 2 if i < 2 * len(parts) / 3 else 3
        items.append(Item(f"{tid}#{c}", tid, _clean_refs(q.strip()), _clean_refs(_dedent(keys[c])).strip(), level, bool(BLOCK.search(q)), _word(q)))
    for n, (full, letter) in enumerate(exs):
        it = _example_item(tid, full, letter, n, len(exs))
        if it and fixes.get(letter, True) is not False:
            items.append(it)
    title = re.split(r"\s+—\s+", lines[0], maxsplit=1)[-1].strip()
    return Lesson(tid, title, lines[1].strip() if len(lines) > 1 else "", _clean_refs(vocab), _clean_refs(idea), rules,
                  _clean_refs(bad.group(1).strip()) if bad else "", tuple(exs), tuple(items))


def _needed(note: str, part: str) -> bool:
    """Is this convention worth saying with this one question?"""
    low = part.lower()
    if re.search(r"domains? and ranges?", note) and not re.search(r"domain|range", low):
        return False
    if re.match(r"^(?:Round|Give (?:exact|decimals|answers|probab)|Use \$g)", note) and len(re.findall(r"[a-z]{2,}", low)) > 5 and not re.search(
            r"\b(?:find|solve|evaluate|compute|calculate|estimate|predict|write|how (?:far|long|much|many|fast|high|deep)|what is|length|area|volume|approximate|convert|express)\b", low):
        return False  # "True or false? …" has nothing to round
    if re.match(r"^(?:Round|Give decimals|Give answers to)", note):
        return not re.search(r"\bround\b|nearest|significant|decimal", low)
    if re.search(r"\$g = 9\.8", note) and "g =" in part:
        return False
    if note.startswith("Use the density table"):
        return False
    return True


def _join(lead: str, part: str) -> str:
    lead = lead.strip()
    if re.match(r"^(?:\[|\|)", part):
        return f"{lead}\n\n{part}"
    return f"{lead} {part}"


def _append(q: str, note: str) -> str:
    """The note goes after the words, before any figure."""
    m = BLOCK.search(q) or TABLE.search(q)
    if m and q[m.end():].strip() == "":
        return f"{q[: m.start()].rstrip()} {note}\n\n{q[m.start():]}"
    return f"{q.rstrip()} {note}"


def _example_item(tid: str, full: str, letter: str, n: int, total: int) -> Item | None:
    """A worked example as a question: what's asked before its first step, and the steps as the answer."""
    head = re.sub(r"^\*\*Example [A-Z](?: \(.*?\))?\.?\*\*\s*", "", full, count=1, flags=re.S)
    m = re.search(r"(?m)^(?:- |\(1\) )", head)
    if not m:
        return None
    q, steps = head[: m.start()].strip(), head[m.start():].strip()
    if not q or _bare(q) or _leans(q) or len(steps) < 20:
        return None
    if BLOCK.search(steps) or TABLE.search(steps):
        return None  # the picture or table belongs to the question
    return Item(f"{tid}#{letter}", tid, q, steps, min(3, 1 + n * 3 // max(total, 1)), bool(BLOCK.search(q)), _word(q))


# --------------------------------------------------------------------------- the whole bank
_CACHE: dict[tuple, Lesson] = {}


def lesson(cat: Catalog, tid: str) -> Lesson | None:
    p = maps.lesson_index(cat.ws).get(tid) if cat.ws is not None else None
    if not p:
        return None
    k = (str(p), p.stat().st_mtime_ns)
    if k not in _CACHE:
        _CACHE[k] = parse(p)
    return _CACHE[k]


def items(cat: Catalog, tid: str) -> list[Item]:
    le = lesson(cat, tid)
    return list(le.items) if le else []
