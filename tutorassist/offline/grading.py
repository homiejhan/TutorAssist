"""Marks a student's typed answers against a document's own answer key, and logs the result.

``mark()`` compares one answer with exact math (sympy, through ``mathcheck``): equal forms,
answers in any order, intervals against inequalities, rounded decimals. It says ``unsure``
rather than guess, and the tutor is asked about those before anything is saved. ``Log`` then
does what follows a graded eval: topics checked off, missed ones first in the queue,
strengths and weaknesses, and homework weighted to what was missed.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import sympy as sp

from . import mathcheck as mc
from . import papers
from .mathcheck import NotMath
from .topics import Ask, Finder, Unclear

RIGHT, WRONG, UNSURE = "right", "wrong", "unsure"


@dataclass
class Mark:
    n: int
    verdict: str
    typed: str = ""
    want: str = ""      # the key's answer, short
    why: str = ""
    topic: str = ""


# --------------------------------------------------------------------------- reading what was typed
_NUMBERED = re.compile(r"^\s*(?:#|q(?:uestion)?\.?\s*|problem\s*)?(\d{1,2})\s*(?:[.):]|\s-\s|\s+(?=\S))\s*(.*)$", re.I)
SKIPPED = re.compile(r"^[\s(.\-]*(?:skip(?:ped)?|blank|left blank|n/?a|none|idk|i don'?t know|didn'?t (?:do|answer|finish|get to it)|no answer|[-–—]+|\?+|\.+)?[\s).!]*$", re.I)
SAID_RIGHT = re.compile(r"^\W*(?:right|correct|✓|✔|good|yes ✓|full credit)\W*$|\((?:right|correct)\)\s*$|[✓✔]\s*$", re.I)
SAID_WRONG = re.compile(r"^\W*(?:wrong|incorrect|✗|✘|missed(?: it)?|no credit)\W*$|\((?:wrong|incorrect|missed)\)\s*$|[✗✘]\s*$", re.I)
_LIST = r"((?:(?:#|numbers?|questions?|problems?|and|&|,|\s|to|-|–)*\d{1,2}(?!\s*(?:%|/|out of)))+)"
_ALL = r"(?:everything|(?:them )?all(?: of (?:them|it|the (?:questions?|problems?)))?|every (?:question|problem|one)|(?:a )?perfect(?:ly| score)?|100\s*%?|aced(?: it| the \w+)?|nailed(?: it| the \w+)?|no mistakes|(?:didn'?t|did not) (?:miss|get) (?:any(?:thing)?|one|a single one)(?: wrong)?|(?:missed|got) (?:none|nothing)(?: wrong)?)"


def _nums(s: str) -> list[int]:
    out: list[int] = []
    for a, b in re.findall(r"(\d{1,2})(?:\s*(?:-|–|to)\s*(\d{1,2}))?", s):
        out += range(int(a), int(b or a) + 1)
    return list(dict.fromkeys(out))


def missed(text: str) -> list[int] | None:
    """'missed 4 and 7', 'all right except 3', 'perfect' → the problems missed, or None when it doesn't say."""
    low = re.sub(r"\s+", " ", text.lower().replace("’", "'"))
    m = re.search(rf"\b{_ALL}\b(?: (?:right|correct|well))?,? (?:except|but|besides|other than|apart from)(?: for)?{_LIST}", low)
    if m:
        return _nums(m.group(1))
    m = re.search(rf"\b(?:missed|got wrong|messed up(?: on)?|wrong(?: on)?|incorrect(?: on)?|lost points on|struggled (?:with|on))(?: only| just)?(?: (?:questions?|problems?|numbers?|#))?:?{_LIST}", low) \
        or re.search(rf"\b(?:got|gets?|had){_LIST} (?:wrong|incorrect)", low) or re.search(rf"^{_LIST} (?:(?:were|was|are|is) )?(?:wrong|incorrect|missed)", low)
    if m:
        return _nums(m.group(1))
    if re.search(rf"\b{_ALL}\b", low) and re.search(r"right|correct|perfect|100|aced|nailed|mistake|miss|none|nothing|wrong", low):
        return []
    return None


def read(text: str, n: int) -> dict[int, str] | None:
    """Typed answers by problem number. None when the lines can't be matched to problems."""
    lines = [ln for ln in text.replace("\r", "").split("\n") if ln.strip()]
    if len(lines) == 1:  # "1) 4  2) B  3) 7" on one line: one number to a line
        ks = [int(k) for k in re.findall(r"(?:^|\s)(\d{1,2})[.):](?=\s*\S)", lines[0])]
        if len(ks) > 1 and ks == sorted(set(ks)) and ks[-1] <= n:
            lines = [x for x in re.split(r"(?:^|\s)(?=\d{1,2}[.):]\s*\S)", lines[0]) if x.strip()]
    out: dict[int, str] = {}
    last = 0
    for ln in lines:
        m = _NUMBERED.match(ln)
        k = int(m.group(1)) if m else 0
        if m and last < k <= n and (k == last + 1 or re.match(r"^\s*\d+\s*[.):]", ln) or m.group(2)):
            out[k] = m.group(2).strip()
            last = k
        elif last:
            out[last] = (out[last] + " " + ln.strip()).strip()
        else:
            out = {}
            break
    if out and (len(out) >= n / 2 or len(lines) == len(out)):
        return out
    if len(lines) == n and n > 1:
        return {i: ln.strip() for i, ln in enumerate(lines, 1)}
    if len(lines) == 1:
        bits = _split(lines[0], ",;")
        if len(bits) == n:
            return {i: b for i, b in enumerate(bits, 1)}
    return None


# --------------------------------------------------------------------------- answers as values
WORDS = [  # each row says one thing
    ("none", r"no (?:real )?solutions?|∅|\\emptyset|\\varnothing|empty set|inconsistent|no such|cannot be solved|never true"),
    ("all", r"all (?:real numbers?|reals?)|every real number|infinitely many|infinite(?:ly many)? solutions|identity|\\mathbb\{?R\}?|always true|dependent"),
    ("dne", r"\bdne\b|does(?:n't| not) exist"), ("undefined", r"undefined|not defined"),
    ("prime", r"\bprime\b|not factorable|can(?:'t|not) be factored|does(?:n't| not) factor"),
    ("function", r"is a function"), ("notfunction", r"not a function"),
    ("diverges", r"\bdiverge(?:s|nt)?\b"), ("converges", r"\bconverge(?:s|nt)?\b"),
    ("yes", r"^\W*(?:yes|true)\b"), ("no", r"^\W*(?:no|false)\b(?! (?:real )?solution)"),
]


def word(s: str) -> str:
    low = s.lower().replace("’", "'")
    hits = [k for k, pat in WORDS if re.search(pat, low)]
    if "notfunction" in hits and "function" in hits:
        hits.remove("function")
    return hits[0] if hits else ""


def _split(s: str, seps: str) -> list[str]:
    """Split where no bracket is open."""
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += ch in "([{"
        depth -= ch in ")]}" and depth > 0
        if ch in seps and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    return [x.strip() for x in [*out, cur] if x.strip()]


def plain(s: str) -> str:
    """Typed math the way people type it → the notation ``mathcheck`` reads."""
    s = s.strip().replace("−", "-").replace("–", "-").replace("’", "'")
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ]+", lambda m: "^{" + m[0].translate(_UNUP) + "}", s)
    s = re.sub(r"[₀₁₂₃₄₅₆₇₈₉]+", lambda m: "_{" + m[0].translate(_UNDOWN) + "}", s)
    s = re.sub(r"([∛∜])\s*(?:\(([^()]*)\)|(\w+))", lambda m: f"\\sqrt[{'3' if m[1] == '∛' else '4'}]{{{m[2] or m[3]}}}", s)
    s = re.sub(r"·|×", r"\\cdot ", s).replace("÷", "/")
    s = re.sub(r"\*\*", "^", s)
    s = re.sub(r"(?<![\w.^/])(-?)(\d+)\s+(\d+)\s*/\s*(\d+)(?![\w(])", r"\1(\2+\\frac{\3}{\4})", s)  # 4 2/3
    s = re.sub(r"(?<![\w.^/})])(\d+)\s*/\s*(\d+)(?=\s?(?:[A-Za-z(\\√πθ]))(?!\s?(?:or|and|at)\b|\s[A-Za-z]{2,})", r"\\frac{\1}{\2}", s)  # 1/3x is a third of x
    s = re.sub(r"(?<![\\A-Za-z])(?:sqrt|√)\s*\(", r"\\sqrt(", s)
    s = re.sub(r"(?:√|(?<![\\A-Za-z])sqrt\s*)(\d+|[a-z])", r"\\sqrt{\1}", s)
    out, i = "", 0
    while (j := s.find("\\sqrt(", i)) >= 0:  # \sqrt( … ) → \sqrt{ … }
        d, k = 1, j + 6
        while k < len(s) and d:
            d += {"(": 1, ")": -1}.get(s[k], 0)
            k += 1
        s = s[:j] + "\\sqrt{" + s[j + 6: k - (d == 0)] + "}" + s[k:]
        i = j + 6
    s = re.sub(r"\^\s*\(([^()]*)\)", r"^{\1}", s)
    s = re.sub(r"\^\s*(-?\d{2,}|-\w)", r"^{\1}", s)
    s = re.sub(r"(?<![\\A-Za-z])(pi|theta|infinity|infty|inf|oo)(?![A-Za-z])", lambda m: {"pi": r"\pi ", "theta": r"\theta "}.get(m.group(1), r"\infty "), s, flags=re.I)
    s = re.sub(r"π", r"\\pi ", s).replace("∞", r"\infty ").replace("θ", r"\theta ").replace("∪", r"\cup ").replace("±", r"\pm ")
    s = re.sub(r"(?<=[\])\s])U(?=[\s\[(])", r"\\cup ", s)
    s = re.sub(r"(?<![\\A-Za-z])(arcsin|arccos|arctan|sinh|cosh|tanh|sin|cos|tan|sec|csc|cot|ln|log)(?![A-Za-z])", r"\\\1", s)
    s = s.replace("<=", r"\le ").replace(">=", r"\ge ").replace("=<", r"\le ").replace("=>", r"\ge ").replace("!=", r"\ne ")
    s = re.sub(r"(?<=\d)\s*(?:degrees?|deg)\b", "°", s)
    s = re.sub(r"\+\s*/\s*-|\+-", r"\\pm ", s)
    return s


UNIT = re.compile(r"(?<=[\d})])(?:(?=\s*\\)|\s*(?=[A-Za-z]{2})|\s+)(?:\\text\{[^}]*\}|\\,\\text\{[^}]*\}|(?:sq(?:uare)?\.? |cubic )?(?:units?|cm|mm|km|m|ft|feet|foot|in|inches|inch|yd|yards?|mi|miles?|kg|g|mg|lb|lbs|pounds?|oz|n|j|w|hz|s|sec|seconds?|min|minutes?|"
                  r"h|hr|hrs|db|pa|kpa|rad|au|mol|hours?|days?|weeks?|months?|years?|l|ml|liters?|gallons?|mph|people|students?|dollars?|cents?|ways|terms?)(?:\s*(?:/|\\cdot|·|per)\s*\w+)*(?:\^?\{?[23²³]\}?)?)\.?(?=\s*(?:$|[,;)|≈=]|\\approx|\b(?:or|and|at|by|when|after|if|per)\b))", re.I)


@dataclass
class El:
    """One piece of an answer: a value, a relation, a point or interval, or a set of numbers."""
    kind: str                 # value | rel | tuple
    v: object = None
    sides: tuple = ()
    ops: tuple = ()
    br: str = ""
    src: str = ""
    alts: tuple = ()          # the same thing said again: "49π/3 ≈ 51.3"


def _el(s: str) -> list[El]:
    s = s.strip().rstrip(".").strip()
    if "\\pm" in s or "\\mp" in s:
        a = s.replace("\\pm", "+").replace("\\mp", "-")
        b = s.replace("\\pm", "-").replace("\\mp", "+")
        return _el(re.sub(r"(^|[=(,])\s*\+", r"\1", a)) + _el(b)
    m = re.fullmatch(r"(?:([A-Za-z](?:_\{?\w+\}?)?)\s*)?(\\left)?([(\[])(.*?)(?:\\right)?([)\]])", s, re.S)
    if m:
        bits = _split(m.group(4), ",")
        if len(bits) > 1:
            return [El("tuple", v=tuple(_value(b) for b in bits), br=m.group(3) + m.group(5), src=s)]
    if "\\approx" in s or "≈" in s:
        first, *more = [x for x in re.split(r"\\approx|≈", s) if x.strip()]
        e, *none = _el(first)
        alts = [_value(x) for x in more]
        if e.kind == "rel":
            return [El("rel", sides=e.sides, ops=e.ops, src=s, alts=tuple(alts))]
        return [El("value", v=alts[-1] if e.v.is_Symbol else e.v, src=s, alts=tuple(alts))] if e.kind == "value" and not none else [e, *none]
    if mc._REL.search(s):
        sides, ops = mc.chain(s)
        return [El("rel", sides=tuple(sides), ops=tuple(ops), src=s)]
    return [El("value", v=_value(s), src=s)]


def _value(s: str):
    s = s.strip()
    if re.fullmatch(r"[-+]?\s*\\infty\s*", s):
        return -sp.oo if s.lstrip().startswith("-") else sp.oo
    v = mc.expr(s)
    if v.has(sp.zoo, sp.nan):
        raise NotMath("undefined")
    return v


_NAME = r"(?:[A-Za-z](?:'+|\^\{?-1\}?|_\{?\w+\}?)?\s*(?:'+)?\s*\([A-Za-z0-9]\)|\\frac\{d[A-Za-z]\}\{d[A-Za-z]\}|d[A-Za-z]\s*/\s*d[A-Za-z]|y'+)"


def _clean(s: str) -> str:
    s = s.replace("\\left", "").replace("\\right", "").replace("\\arrow", "\\rightarrow") if re.search(r"\\(?:left|right)[(\[|{}\])]", s) else s
    s = re.sub(rf"(^|[;,])\s*{_NAME}\s*=(?=[^=]*(?:$|[;,]))", r"\1", s)  # f'(x) = …: only what it equals counts
    s = re.sub(r"\+\s*c\s*$", "+ C", s)
    s = re.sub(r"\\(?:text|mathrm)\{\s*(?:or|and)\s*\}", ";", s)
    s = re.sub(r"\\(?:quad|qquad|;|,|!|:| )", " ", s)
    s = re.sub(r"\\(?:text|mathrm)\{[^}]*\}(?:\^\{?\d\}?)?", " ", s)
    s = re.sub(r"(?<=\d)\{?,\}?(?=\d{3}(?!\d))", "", s)
    s = re.sub(r"\\\$|\$|\\%|%", "", s)
    return s.strip()


def elements(s: str) -> list[El]:
    """'x = 3 or x = -13' → two pieces. Raises NotMath."""
    s = _clean(s)
    s = re.sub(r"\\left(?![a-z])|\\right(?![a-z])", "", s)
    m = re.fullmatch(r"\s*(?:[A-Za-z]\s*(?:=|\\in)\s*)?\\?\{(.*)\\?\}\s*", s, re.S)
    if m:
        s = m.group(1).rstrip("\\")
    s = re.sub(r"\b(?:or|and|at)\b|&", ";", s, flags=re.I)
    out: list[El] = []
    for piece in _split(s, ";"):
        for u in re.split(r"\\cup(?![a-z])", piece):
            bits = _split(u, ",")
            for b in bits:
                b = UNIT.sub(" ", b).strip()
                if b:
                    out += _el(b)
    return out


def _set(els: list[El]) -> sp.Set | None:
    """Inequalities and intervals as a set of reals, so x > 5 and (5, ∞) can be compared."""
    out = sp.S.EmptySet
    for e in els:
        if e.kind == "tuple" and len(e.v) == 2 and all(getattr(v, "is_extended_real", False) and v.is_number for v in e.v):
            if not (e.v[0] < e.v[1]) == True:  # noqa: E712
                return None
            out |= sp.Interval(e.v[0], e.v[1], left_open=e.br[0] == "(", right_open=e.br[1] == ")")
        elif e.kind == "rel" and all(o in ("<", ">", "<=", ">=") for o in e.ops):
            got = sp.S.Reals
            syms = {y for x in e.sides for y in x.free_symbols}
            if len(syms) != 1:
                return None
            v = syms.pop()
            for a, o, b in zip(e.sides, e.ops, e.sides[1:]):
                if b == v and not a.has(v):
                    a, b, o = b, a, {"<": ">", ">": "<", "<=": ">=", ">=": "<="}[o]
                if a != v or not b.is_number:
                    return None
                got &= {"<": sp.Interval.open(-sp.oo, b), ">": sp.Interval.open(b, sp.oo), "<=": sp.Interval(-sp.oo, b), ">=": sp.Interval(b, sp.oo)}[o]
            out |= got
        else:
            return None
    return out


def _rounded(a, b, typed: str) -> bool:
    """Is a typed decimal the exact value to the digits it was given to (at least two)?"""
    m = re.search(r"\d*\.(\d+)", typed)
    if not m:
        return False
    try:
        u, v = float(sp.N(a)), float(sp.N(b))
    except (TypeError, ValueError):
        return False
    return abs(u - v) <= .5001 * 10 ** -len(m.group(1)) and (len(m.group(1)) >= 2 or abs(v) >= 10 or abs(u - v) < 1e-9) or abs(u - v) < 1e-9


def _same_value(a, b, sa: str, sb: str, loose: bool) -> bool:
    if a is sp.oo or b is sp.oo or a == -sp.oo or b == -sp.oo:
        return a == b
    if mc.agree(a, b):
        return True
    if not (getattr(a, "is_number", False) and getattr(b, "is_number", False)):
        return False
    if _rounded(b, a, sa) or _rounded(a, b, sb):
        return True
    try:
        return loose and abs(complex(sp.N(a)) - complex(sp.N(b))) <= .006 * abs(complex(sp.N(b)))
    except (TypeError, ValueError):
        return False


def _same(t: El, k: El, loose: bool) -> bool:
    """t is what was typed, k comes from the key."""
    if k.alts or k.kind == "rel" and len(k.sides) > 2 and set(k.ops) == {"="}:
        rhs = t.v if t.kind == "value" else t.sides[-1] if t.kind == "rel" and set(t.ops) == {"="} else None
        said = [*k.alts, *([k.v] if k.kind == "value" else k.sides[1:])]
        if rhs is not None and any(_same_value(rhs, v, t.src, k.src, loose) for v in said):
            return True
        k = El(k.kind, v=k.v, sides=k.sides, ops=k.ops, br=k.br, src=k.src)
    if t.kind == "tuple" or k.kind == "tuple":
        return t.kind == k.kind and len(t.v) == len(k.v) and t.br == k.br and all(_same_value(a, b, t.src, k.src, loose) for a, b in zip(t.v, k.v))
    if t.kind == "value" and k.kind == "value":
        return _same_value(t.v, k.v, t.src, k.src, loose)
    if t.kind == "rel" and k.kind == "rel":
        if len(t.sides) == len(k.sides) and any(ops == k.ops and all(_same_value(a, b, t.src, k.src, loose) for a, b in zip(sides, k.sides))
                                                for ops, sides in ((t.ops, t.sides), (tuple({"<": ">", ">": "<", "<=": ">=", ">=": "<="}.get(o, o) for o in t.ops[::-1]), t.sides[::-1]))):
            return True
        if set(t.ops) != {"="} or set(k.ops) != {"="}:
            return False
        if t.sides[0] == k.sides[0] and _same_value(t.sides[-1], k.sides[-1], t.src, k.src, loose):
            return True
        if t.sides[0].is_Symbol and k.sides[0].is_Symbol and not (t.sides[-1].free_symbols or k.sides[-1].free_symbols):
            return False  # x = 3 isn't y = 3
        a, b = t.sides[0] - t.sides[-1], k.sides[0] - k.sides[-1]  # the same line, written another way
        if not a.free_symbols or a.free_symbols != b.free_symbols or mc.agree(b, 0):
            return False
        r = sp.simplify(a / b) if b != 0 else sp.S.Zero
        return bool(r.is_number and r != 0)
    rel, val = (t, k) if t.kind == "rel" else (k, t)
    if set(rel.ops) != {"="}:
        return False
    return _same_value(val.v, rel.sides[-1], t.src, k.src, loose)


def _match(ts: list[El], ks: list[El], loose: bool) -> tuple[int, int]:
    """How many of the key's pieces were typed, and how many typed pieces match nothing."""
    left = list(ts)
    hit = 0
    for k in ks:
        i = next((i for i, t in enumerate(left) if _same(t, k, loose)), None)
        if i is not None:
            left.pop(i)
            hit += 1
    return hit, len(left)


# --------------------------------------------------------------------------- the key
_ANS = re.compile(r"\*\*(?:Answers?|Solutions?|Final answer)[:.]?\*\*:?\s*", re.I)
_PART = re.compile(r"(?:^|(?<=[\s;,]))\(([a-h])\)\s*")


def key_parts(key: str) -> dict[str, str]:
    """'(a) … (b) …' → {'a': …, 'b': …}; {'': key} when there are no parts."""
    t = papers.BLOCK.sub("", key)
    ms = list(re.finditer(r"(?m)^\s*\(([a-h])\)\s*", t)) or [m for m in _PART.finditer(t)]
    if len(ms) < 2 or [m.group(1) for m in ms] != [chr(97 + i) for i in range(len(ms))]:
        return {"": re.sub(r"^\s*\(a\)\s*", "", t)}
    return {m.group(1): t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)].strip() for i, m in enumerate(ms)}


def final(key: str) -> tuple[str, bool]:
    """The answer inside a worked key, and whether the key marks it as the answer."""
    got, sure = _final(key)
    return (got, sure) if re.search(r"[^\W_]|∅", got) else (key.strip(), False)  # "+" or "- **" is no answer


def _final(key: str) -> tuple[str, bool]:
    m = list(_ANS.finditer(key))
    t = key[m[-1].end():] if m else key
    if m:
        t = t.split("\n")[0] if t.split("\n")[0].strip() else t
    t = re.split(r"\s*(?:\bCheck\b|✓|\((?:Quadrant|GCF|Theorem|since|because)\b)", t)[0]
    if m and re.search(r"\w", t):
        return t.strip().rstrip(".;").strip(), True
    if m:  # a list or a table: nothing short to compare with
        return key[m[-1].end():].strip() or key.strip(), False
    if re.match(r"^\W*[A-E]\W*(?:\(|$)", t.strip()):  # multiple choice: "A ($f + h \\le 14$)."
        return t.strip().rstrip("."), True
    ms = mc.math_in(t)
    if not ms:
        return t.strip().rstrip("."), len(t) < 40
    if len(ms) == 1:
        return _last(ms[0]), True
    return _last(ms[-1]), False


def _last(m: str) -> str:
    """The end of a line of work: '3x = 12 ⇒ x = 4' → 'x = 4'; '2/6 = 1/3' → '1/3'."""
    m = re.split(r"\\(?:Rightarrow|implies|to|Longrightarrow)(?![a-z])", m)[-1]
    sides = re.split(r"(?<![<>!])=|\\approx", m)
    if len(sides) > 2 or len(sides) == 2 and not re.fullmatch(r"\s*[A-Za-z](?:_\{?\w+\}?|'|\([a-z]\))?\s*", sides[0]):
        return sides[-1].strip()
    return m.strip()


def _maths(s: str) -> str:
    """A key's answer with its words taken out: '15 chips, $x = 3$ or $5$' → '15, x = 3 ; 5'."""
    if "$" not in s.replace(r"\$", ""):
        return _unworded(re.sub(rf"(?<=\d)\s+(?!{_FN})[a-z][a-z ]*(?=,|;|$)", "", s.replace(r"\$", ""), flags=re.I))[0]
    out = []
    for i, bit in enumerate(re.split(r"\$+", s.replace(r"\$", ""))):
        if i % 2:
            out.append(bit)
        else:
            nums = re.findall(r"(?<![\w.])-?\d+(?:,\d{3})*(?:\.\d+)?(?![\w.]\d)", bit)
            out.append(" ; " + " ; ".join(nums) + " ; " if nums else " ; ")
    return "".join(out).strip(" ;")


FORMS = [(r"\bfactor", "factored"), (r"\bsimplest form|\blowest terms|\breduce\b|\bsimplify", "simplified"), (r"\bexpand|\bmultiply out|\bstandard form", "in the form it asks for")]


def _form(question: str, typed: str, want: str, raw: str) -> str:
    """Right value, wrong form? Factoring a quadratic isn't done by copying it."""
    norm = lambda s: re.sub(r"\s|\\left|\\right|\{|\}|\\,|\\cdot|\*", "", s).lower()  # noqa: E731
    t = norm(typed)
    if len(t) > 3 and t != norm(want) and any(norm(m) == t for m in mc.math_in(question)):
        return "that's the expression it started with"
    for pat, name in FORMS:
        if re.search(pat, question, re.I):
            if name == "factored" and t.count("(") < norm(want).count("("):
                return "equal, but not fully factored"
            if name == "simplified":
                m = re.fullmatch(r"-?(\d+)/(\d+)", t)
                if m and sp.gcd(int(m.group(1)), int(m.group(2))) > 1:
                    return "equal, but not in simplest form"
                if len(re.sub(r"\s", "", raw)) > 2 * len(re.sub(r"\\[a-z]+", "", norm(want))) + 4:
                    return "equal, but maybe not simplified"
    return ""


def _shapes(ts: list[El], ks: list[El]) -> list[El]:
    """'1, -1, 2' and 'x = 1, y = -1, z = 2' for the point (1, -1, 2), and the other way round."""
    def rhs(e):
        return e.v if e.kind == "value" else e.sides[-1] if e.kind == "rel" and set(e.ops) == {"="} and e.sides[0].is_Symbol else None
    if len(ks) == 1 and ks[0].kind == "tuple" and len(ts) == len(ks[0].v) and all(rhs(e) is not None for e in ts):
        return [El("tuple", v=tuple(rhs(e) for e in ts), br=ks[0].br, src=", ".join(e.src for e in ts))]
    if len(ts) == 1 and ts[0].kind == "tuple" and len(ks) == len(ts[0].v) and all(k.kind == "rel" and rhs(k) is not None for k in ks):
        return [El("rel", sides=(k.sides[0], v), ops=("=",), src=ts[0].src) for k, v in zip(ks, ts[0].v)]
    return ts


_FN = r"(?:arc)?(?:sin|cos|tan|sec|csc|cot|ln|log|sqrt|pi|theta|and\b|or\b)"
_MATHY = re.compile(r"^(?:arc)?(?:sinh?|cosh?|tanh?|sec|csc|cot)$|^(?:ln|log|exp|sqrt|pi|theta|inf|infinity|infty|and|or|alpha|beta|omega|abs|DNE)$|^[a-z]?(?:sin|cos|tan|ln|log|sqrt|pi)[a-z]?$", re.I)


def _unworded(t: str) -> tuple[str, bool]:
    """'each angle is 63°' → '63°': plain words can't be compared, the math among them can."""
    ws = [w for w in re.findall(r"(?<![\\A-Za-z])[A-Za-z]{3,}(?![A-Za-z(^])", t) if not _MATHY.match(w)]
    s = re.sub(r"\s(?:on|for|when|where|with|if|to|is|are|than|in|by)\s(?=\s*[-\d([A-Za-z\\√π∞])", " ; ", t)
    for w in sorted(set(ws), key=len, reverse=True):
        s = re.sub(rf"(?<![\\A-Za-z]){re.escape(w)}(?![A-Za-z(^])", " ; ", s)
    s = re.sub(r"(?:\s*;\s*)+", " ; ", s).strip(" ;:")
    return (s if s else t), bool(ws)


def _named(ks: list[El]) -> bool:
    """x = 1, y = 2: which value goes with which name matters."""
    return len(ks) > 1 and all(k.kind == "rel" and set(k.ops) == {"="} for k in ks) and len({str(k.sides[0]) for k in ks}) == len(ks)


def mark(question: str, key: str, typed: str) -> tuple[str, str, str]:
    """(verdict, why, the key's answer). Never guesses: what it can't settle is ``unsure``."""
    try:
        return _mark(question, key, typed)
    except (TypeError, ValueError, AttributeError, ZeroDivisionError, RecursionError, NotImplementedError):  # odd math: a person can read it
        return UNSURE, "I can't work this one out", final(key)[0]


def _mark(question: str, key: str, typed: str) -> tuple[str, str, str]:
    kp = key_parts(key)
    want = "; ".join(f"({k}) {final(v)[0]}" if k else final(v)[0] for k, v in kp.items())
    if SAID_RIGHT.search(typed):
        return RIGHT, "", want
    if SAID_WRONG.search(typed):
        return WRONG, "", want
    if SKIPPED.match(typed) and word(want) != "none":
        return WRONG, "skipped", want
    if len(kp) > 1:
        ms = list(re.finditer(r"(?:^|(?<=[\s;,]))\(?([a-h])[).:]\s*", typed))
        tp = {m.group(1): typed[m.end(): n.start() if n else len(typed)].strip(" ,;") for m, n in zip(ms, [*ms[1:], None])}
        if not tp:
            bits = _split(typed, ";") if ";" in typed else _split(typed, ",")
            if len(bits) != len(kp):
                return UNSURE, "I can't match it to the parts", want
            tp = dict(zip(kp, bits))
        got = {k: _one(question, v, tp.get(k, "")) for k, v in kp.items()}
        bad = [k for k, (r, _) in got.items() if r == WRONG]
        maybe = [k for k, (r, _) in got.items() if r == UNSURE]
        if bad:
            return WRONG, "part " + ", ".join(f"({k})" for k in bad), want
        if maybe:
            return UNSURE, f"part {', '.join(f'({k})' for k in maybe)}: {got[maybe[0]][1]}", want
        return RIGHT, "", want
    v, why = _one(question, key, typed)
    return v, why, want


def _squash(s: str) -> str:
    return re.sub(r"[\s$*{}]|\\(?:left|right|text|dfrac|tfrac|frac|,|;|quad)", "", s).lower().rstrip(".")


def _unit(s: str) -> str:
    m = list(UNIT.finditer(re.sub(r"\$|\\text\{([^}]*)\}|\\[,;: ]", lambda m: m.group(1) or " ", s)))
    u = re.sub(r"[\s.\\]", "", m[-1].group(0)).lower() if m else ""
    u = re.sub(r"^(?:sq(?:uare)?)(.+)", r"\1²", u).replace("^2", "²").replace("^3", "³")
    long = {"feet": "ft", "foot": "ft", "inches": "in", "inch": "in", "yards": "yd", "yard": "yd", "miles": "mi", "mile": "mi", "seconds": "s", "sec": "s", "second": "s", "minutes": "min",
            "minute": "min", "hours": "h", "hour": "h", "hrs": "h", "hr": "h", "meters": "m", "pounds": "lb", "lbs": "lb", "pound": "lb"}
    return "" if u in ("unit", "units", "") or not re.match(r"[a-z]", u) else long.get(u, u)


def _clean_key(want: str) -> bool:
    """Is the key's answer just math (with units, "or", labels), so that a mismatch means wrong?"""
    rest = UNIT.sub(" ", re.sub(r"\$[^$]*\$", " 1 ", want.replace(r"\$", ""))) if "$" in want else want if re.search(r"\\|\d", want) else "words here"
    rest = re.sub(r"\\[a-z]+|\b(?:or|and|about|approximately|exactly|at|by|length|width|radius|area|volume|perimeter|speed|time|height|center|vertex|slope|maximum|minimum|max|min|point|optimum|degree)\b", " ", rest, flags=re.I)
    return not re.search(r"[A-Za-z]{3,}", re.sub(r"[a-z]+(?=\()", "", rest))


def _one(question: str, key: str, typed: str) -> tuple[str, str]:
    want = re.sub(r"\\[;,!:]", " ", final(key)[0])
    if _squash(typed) in (_squash(want), _squash(show(want))):
        return RIGHT, ""
    wp, tp = _split(want, ";"), _split(typed, ";")
    if len(wp) > 1:
        tp = tp if len(tp) == len(wp) else _split(typed, ",")
        if len(tp) == len(wp):
            got = [_mark1(question, f"**Answer:** {w}", t) for w, t in zip(wp, tp)]
            bad = next((g for g in got if g[0] == WRONG), None) or next((g for g in got if g[0] == UNSURE), None)
            return bad or (RIGHT, "")
    return _mark1(question, key, typed)


def _mark1(question: str, key: str, typed: str) -> tuple[str, str]:
    if SKIPPED.match(typed) and word(final(key)[0]) != "none":
        return WRONG, "skipped"
    want, sure = final(key)
    t = typed.strip().rstrip(".")
    if word(want) == "none" and re.fullmatch(r"\W*none\W*|\s*[∅ø]\s*", t, re.I):
        return RIGHT, ""
    choice = re.match(r"^\(?([A-Ea-e])\)?(?:[.):(]|$)", re.sub(r"[$*\s]", "", want))
    if choice and re.fullmatch(r"\(?[A-Ea-e]\)?\.?", t):
        return (RIGHT if t.strip("(). ").upper() == choice.group(1).upper() else WRONG), ""
    wk, wt = word(want) or (word(key) if not sure else ""), word(t)
    if wt or wk:
        if wt == wk:
            num = lambda s: set(re.findall(r"\d+(?:\.\d+)?", s))  # noqa: E731
            if not num(t) <= num(want):
                return UNSURE, "the words match but the numbers don't"
            return (UNSURE, "the question asks for a reason too") if wt in ("yes", "no") and re.search(r"explain|why|justify|name the|which (?:theorem|postulate)", question, re.I) else (RIGHT, "")
        if wt and wk and {wt, wk} != {"none", "no"}:
            return WRONG, ""
        if wk and not re.search(r"\d", t):
            return UNSURE, "I can't compare the words"
        if wk in ("none", "all", "dne", "undefined", "prime") and sure:
            return WRONG, ""
        if wt and not wk and sure and re.search(r"\d", want):
            return WRONG, ""
        if wt or word(want):
            return UNSURE, "I can't compare the words"
    flagged, sure = sure, sure and _clean_key(want)
    try:
        ks = elements(_maths(want))
        if not ks:
            raise NotMath("no math")
    except (NotMath, ValueError, TypeError):
        same = re.sub(r"[\W_]+", "", want.lower()) == re.sub(r"[\W_]+", "", t.lower())
        return (RIGHT, "") if same else (UNSURE, "I can't read the answer key's answer as math")
    ub = _unit(want)
    t = re.sub(rf"(?<=\d)\s*{re.escape(ub)}\s*$", "", t) if ub else t  # "12m" for 12 m
    t, wordy = _unworded(re.sub(rf"(?<=\d)\s+(?!{_FN})[a-z]{{3,}}[a-z ]*(?=,|;|$)", "", t, flags=re.I))
    p = plain(t)
    if "°" in want or "°" in p or "\\circ" in want:  # 65 and 65° are the same answer
        strip = lambda s: re.sub(r"°|\^\{?\\circ\}?", "", s)  # noqa: E731
        if "\\pi" not in p and "\\pi" not in want:
            p = strip(p)
            ks = elements(strip(_maths(want)))
    if re.fullmatch(r"\s*-?[\d./]+(?:\s+-?[\d./]+)+\s*", p):
        return UNSURE, "I can't tell where one number ends"
    both = bool(re.search(r"\band\b|&", t))
    try:
        ts = elements(p)
        if not ts:
            raise NotMath("no math")
    except (NotMath, ValueError, TypeError):
        return UNSURE, "I can't read that as math"
    ts = _shapes(ts, ks)
    hit, extra = _match(ts, ks, False)
    loose = bool(re.search(r"≈|\\approx|about|nearest|round|decimal", want + question + key, re.I)) or bool(re.search(r"\d\.\d", want))
    if loose and (hit < len(ks) or extra) and _match(ts, ks, True) == (len(ks), 0):
        return UNSURE, "close to the key's answer, so it may be rounding"
    if hit == len(ks) and not extra:
        if _named(ks) and all(e.kind == "value" for e in ts) and not all(_same(a, b, False) for a, b in zip(ts, ks)):
            return UNSURE, "the right numbers in another order"
        f = _form(question, p, _maths(want), typed)
        if f:
            return (WRONG if f.startswith("that's") else UNSURE), f
        if re.search(r"\bexact", question, re.I) and re.search(r"\d\.\d", t) and not re.search(r"\d\.\d", want):
            return UNSURE, "a decimal, and the question asks for an exact answer"
        return RIGHT, ""
    if any(e.kind == "rel" and set(e.ops) != {"="} or e.kind == "tuple" and (e.br != "()" or {sp.oo, -sp.oo} & set(e.v)) for e in ts + ks):
        a, b = _set(ts), _set(ks)
        if both and a is not None and len(ts) > 1 and all(e.kind == "rel" for e in ts):  # "x > -3 and x < 5"
            a = sp.Intersection(*[_set([e]) for e in ts])
        if a is not None and b is not None:
            if a == b:
                return RIGHT, ""
            return (WRONG, "the endpoints' open or closed ends differ") if a.closure == b.closure else (WRONG, "") if sure else (UNSURE, "I can't tell which part of the key is the final answer")
    if len(ks) > 1 and len({str(k.src) for k in ks}) > 1 and hit and not extra:
        if len(ks) == 2 and all(_same(ks[0], k, True) for k in ks):  # '5/4 = 1.25' said both ways
            return RIGHT, ""
        return (WRONG, f"has {hit} of the {len(ks)} answers") if sure else (UNSURE, "I can't tell if that's all of it")
    if len(ts) == len(ks) == 1 and {ts[0].kind, ks[0].kind} == {"rel", "value"} and set((ts + ks)[0].ops or (ts + ks)[1].ops) == {"="}:
        r, v = (ts[0], ks[0]) if ts[0].kind == "rel" else (ks[0], ts[0])
        if any(mc.agree(x, v.v) for x in r.sides):
            return UNSURE, "one is an equation and the other an expression"
    if ks[0].kind == "value" and ts[0].kind == "value" and len(ts) == len(ks):
        if sp.Symbol("C") in ks[0].v.free_symbols and mc.agree(ks[0].v, ts[0].v + sp.Symbol("C")):
            return UNSURE, "right except for the missing + C"
        if "\\pi" in want and "\\pi" not in p and _match([El("value", v=e.v * sp.pi / 180, src=e.src) for e in ts], ks, True) == (len(ks), 0):
            return UNSURE, "right in degrees, and the key is in radians"
    if ks[0].kind == "rel" and "\\pi" in want and "\\pi" not in p and all(e.kind == "value" for e in ts) \
            and _match([El("value", v=e.v * sp.pi / 180, src=e.src) for e in ts], ks, True)[0]:
        return UNSURE, "right in degrees, and the key is in radians"
    if "%" in want and "%" not in typed and len(ts) == len(ks) == 1 and ts[0].kind == ks[0].kind == "value" and mc.agree(ts[0].v * 100, ks[0].v):
        return RIGHT, ""
    ua, ub = _unit(typed), _unit(want)
    if ua and ub and ua != ub:
        return UNSURE, f"in {ua}, and the key is in {ub}"
    if not sure:  # is it anywhere in the work?
        blind = False
        for m in [*mc.math_in(key), *re.findall(r"(?<![\w.$^])-?\d+(?:\.\d+)?(?![\w.$])", want)]:
            for piece in [m, *re.split(r"=|\\Rightarrow|\\implies|\\approx|\\quad|\\le|\\ge|<|>|,|:", m)]:
                try:
                    es = elements(piece) if piece.strip() else []
                except (NotMath, ValueError, TypeError):
                    blind = blind or piece is not m
                    continue
                if any(_same(t, e, True) for t in ts for e in es):
                    return UNSURE, "it shows up in the key's work, but I can't tell if it's the final answer"
        if not blind and not wordy:
            return WRONG, ""
        return UNSURE, "the key's answer has words I can't compare" if flagged else "I can't tell which part of the key is the final answer"
    return WRONG, ""


# --------------------------------------------------------------------------- from a message to marks
def source(ws: Path, name: str, doc: str, day: str) -> tuple[str, papers.Paper] | None:
    """The document being graded: that day's, or the last one before it."""
    root = ws / ".work" / "sources"
    for d in sorted((p.parent.name for p in root.glob(f"*/{name}_{doc}.txt") if p.parent.name <= day), reverse=True)[:1]:
        try:
            return d, papers.Paper.load((root / d / f"{name}_{doc}.txt").read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            return None
    return None


def topic_of(cat, q: papers.Q, around: list[str]) -> str:
    p = papers.like(cat, q, around)
    if not p:
        return ""
    if p.drill:
        ts = papers.drills.BY_ID[p.drill].topics
        return next((t for t in around if t in ts), None) or papers.closest(cat, q.text, around) or ""
    return p.topics[0]


def action(ctx, cat, s: dict, text: str, doc: str = "Eval", judge=None) -> dict:
    """The ``grade`` action for a student's answers. Asks about the ones exact math can't settle."""
    name = s["name"]
    day = ctx.date or ctx.now.date().isoformat()
    got = source(ctx.ws, name, doc, day)
    if not got:
        raise Unclear(f"there's no {papers.NAME[doc]} for {name} to grade against")
    when, paper = got
    if doc == "Eval" and ctx.kind == "feedback" and when != day:
        raise Unclear(f"there's no eval for {name} from that session")
    qs = paper.qs
    miss = missed(text)
    marks: list[Mark] = []
    if miss is not None and not (len(text.strip().splitlines()) > 1 and read(text, len(qs))):
        off = [n for n in miss if not 1 <= n <= len(qs)]
        if off:
            raise Unclear(f"the {papers.NAME[doc]} has {len(qs)} questions, so there's no number {off[0]}")
        marks = [Mark(i, WRONG if i in miss else RIGHT, want=final(q.key)[0]) for i, q in enumerate(qs, 1)]
    else:
        typed = read(text, len(qs))
        if typed is None:
            raise Unclear(f"I couldn't match those answers to the {len(qs)} questions. Put each on its own line, like “1. x = 4”, or say which were missed")
        if len(typed) * 2 < len(qs):
            raise Unclear(f"there are {len(typed)} answers for {len(qs)} questions. Type the rest too (“skipped” for a blank one), or just say which were missed")
        for i, q in enumerate(qs, 1):
            v, why, want = mark(q.text, q.key, typed[i]) if i in typed else (WRONG, "no answer", final(q.key)[0])
            marks.append(Mark(i, v, typed.get(i, ""), want, why))
    open_ = [m for m in marks if m.verdict == UNSURE]
    if open_ and "@grade" in ctx.answers:
        yes = {int(x) for x in ctx.answers["@grade"]}
        for m in open_:
            m.verdict, m.why = RIGHT if m.n in yes else WRONG, ""
    elif open_:
        rows = "\n".join(f"- **{m.n}:** typed {m.typed}; the key says {show(m.want)}" + (f" ({m.why})" if m.why else "") for m in open_)
        if len(open_) == 1:
            m = open_[0]
            raise Ask(f"I marked {len(marks) - 1} of {len(marks)}. **Is number {m.n} right?** They typed {m.typed}; the key says {show(m.want)}" + (f" ({m.why})." if m.why else "."),
                      [{"label": "Right", "ids": [str(m.n)]}, {"label": "Wrong", "ids": []}], "@grade", multi=False)
        ask = Ask(f"I marked {len(marks) - len(open_)} of {len(marks)}. **Which of these are right?**\n{rows}",
                  [{"label": str(m.n), "ids": [str(m.n)]} for m in open_] + [{"label": "None of them", "ids": []}], "@grade")
        ask.numbered = True
        raise ask
    f = Finder(cat, s, ctx.ws)
    sh = f.sheet(when)
    around = list(dict.fromkeys([*(sh.ids if sh else []), *([] if sh and sh.ids else f.queue), *([] if sh and sh.ids and doc == "Eval" else [t for t in f.pool if t in f.covered][-60:])]))
    for m, q in zip(marks, qs):
        m.topic = topic_of(cat, q, around)
    leads = {m.n: lead(q.text) for m, q in zip(marks, qs) if m.verdict == WRONG}
    return {"op": "grade", "student": name, "doc": doc, "date": when, "marks": [asdict(m) for m in marks], "leads": leads,
            "taught": list(sh.ids) if sh and doc == "Eval" else []}


_SIGNS = {r"\cdot": "·", r"\times": "×", r"\div": "÷", r"\pm": "±", r"\mp": "∓", r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\ne": "≠", r"\neq": "≠", r"\approx": "≈",
          r"\infty": "∞", r"\pi": "π", r"\theta": "θ", r"\alpha": "α", r"\beta": "β", r"\omega": "ω", r"\mu": "μ", r"\lambda": "λ", r"\Delta": "Δ", r"\cup": "∪", r"\cap": "∩",
          r"\circ": "°", r"\angle": "∠", r"\triangle": "△", r"\perp": "⊥", r"\parallel": "∥", r"\cong": "≅", r"\sim": "~", r"\in": "∈", r"\varnothing": "∅", r"\emptyset": "∅",
          r"\Rightarrow": "⇒", r"\to": "→", r"\rightarrow": "→", r"\int": "∫", r"\sum": "Σ", r"\mathbb{R}": "ℝ", r"\ldots": "…", r"\cdots": "…", r"\mid": "|", r"\quad": " ", r"\qquad": " "}
_UP = str.maketrans("0123456789+-n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ")
_DOWN = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_UNUP, _UNDOWN = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ", "0123456789+-n"), str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def show(want: str) -> str:
    """A key's answer in plain characters: the chat has no math typesetting."""
    t = re.sub(r"\\\$", "\x00", want.strip()).replace("$", "").replace("**", "")
    t = re.sub(r"\\(?:left|right|displaystyle|limits)(?![a-z])|\\[,;:!]", "", t).replace("\\ ", " ").replace("{,}", ",")
    t = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"(?<=\d)(\\[dt]?frac\s*(?:\{\d+\}|\d)\s*(?:\{\d+\}|\d))", r" \1", t)  # 4½ reads "4 1/2"
    t = re.sub(r"\^\{?\\circ\}?", "°", t)
    t = re.sub(r"((?:\\(?:arc)?(?:sin|cos|tan|sec|csc|cot)|\\ln|\\log)(?:\^\{-1\}|_\{?\w+\}?)?)\s*(\\[dt]?frac\s*(?:\{[^{}]*\}|\d)\s*(?:\{[^{}]*\}|\d))", r"\1(\2)", t)
    t = re.sub(r"\\[A-Za-z]+(?:\{R\})?", lambda m: _SIGNS.get(m[0], m[0]), t)
    wrap = lambda s: s if re.fullmatch(r"-?[\w.√πθ°²³]+", s) else f"({s})"  # noqa: E731
    under = lambda s: s if re.fullmatch(r"[\d.]+|√?\w|[πθ]", s) else f"({s})"  # noqa: E731
    for _ in range(4):  # innermost first
        t = re.sub(r"\\sqrt\[(\w)\]\{([^{}]*)\}", lambda m: {"3": "∛", "4": "∜"}.get(m[1], f"{m[1]}√") + wrap(m[2]), t)
        t = re.sub(r"\\sqrt\s*(?:\{([^{}]*)\}|(\w))", lambda m: "√" + under(m[1] or m[2]), t)
        t = re.sub(r"\\[dt]?frac\s*(?:\{([^{}]*)\}|(\d))\s*(?:\{([^{}]*)\}|(\d))", lambda m: f"{wrap(m[1] or m[2])}/{under(m[3] or m[4])}", t)
        t = re.sub(r"\^(?:\{([-+\dn]+)\}|(\d))", lambda m: (m[1] or m[2]).translate(_UP), t)
        t = re.sub(r"_(?:\{(\d+)\}|(\d))", lambda m: (m[1] or m[2]).translate(_DOWN), t)
        t = re.sub(r"\^\{([^{}]*)\}", r"^(\1)", t)
        t = re.sub(r"_\{([^{}]*)\}", r"_\1", t)
    fn = r"((?:arc)?(?:sinh?|cosh?|tanh?|sec|csc|cot)|ln|log)(?!h)"
    t = re.sub(rf"(?<=[A-Za-z0-9])\\{fn}", r" \\\1", t)
    t = re.sub(rf"\\{fn}(?=[A-Za-z0-9θπ√])", r"\1 ", t)
    t = re.sub(r"\\([A-Za-z]+)", r"\1", t)
    t = re.sub(r"\\([{}|%&#])", r"\1", t)
    return re.sub(r"\s+", " ", re.sub(r"(?<!\\)[{}](?![^{}]*[,;])", "", t) if "\\{" not in want else t).replace("\x00", "$").strip()


def lead(text: str) -> str:
    """What a problem asks for, in a few words: 'find the inverse function'."""
    t = re.sub(r"\*\*|\[.*?\]", "", papers.TABLE.sub("", papers.BLOCK.sub("", text))).strip()
    t = re.split(r"[.:$\n]", t)[0].strip()
    t = re.sub(r"(?:\s+(?:of|for|the|a|an|in|on|to|with|if|when|where|at|by|from|is|are|and|or|that|as|let))+$", "", t, flags=re.I)
    return t[:1].lower() + t[1:] if 3 <= len(t.split()) and len(t) <= 60 else ""


# --------------------------------------------------------------------------- what follows
SOLID, SHAKY = "Solid on ", "Shaky on "


def _own(line: str, start: str) -> str | None:
    m = re.match(rf"^(?:[A-Z][\w .&-]{{2,30}}: )?{start}(.+)$", line)
    return m.group(1) if m else None


def log(d, a: dict) -> None:
    """Carry out a ``grade`` action (``d`` is the Doer)."""
    s, cat = d.student(a["student"]), d.cat
    marks = [Mark(**m) for m in a["marks"]]
    name, doc = s["name"], papers.NAME[a["doc"]]
    right = [m for m in marks if m.verdict == RIGHT]
    rows = []
    for m in marks:
        if m.verdict != RIGHT:
            t = f" · {cat.topics[m.topic].title}" if m.topic in cat.topics else ""
            said = f"typed {m.typed}, the answer is {show(m.want)}" if m.typed and m.want and m.why not in ("skipped", "no answer") else f"{m.why}; the answer is {show(m.want)}" if m.why and m.want else f"the answer is {show(m.want)}" if m.want else ""
            rows.append(f"- **{m.n}** ✗ {said}" + (f" ({m.why})" if m.why and m.typed and m.why != "skipped" else "") + t)
    d.out.append(f"**{name}'s {doc} {d.phrase(a['date'])}: {len(right)} of {len(marks)} right**" + ("\n" + "\n".join(rows) if rows else ""))

    n, bad = Counter(m.topic for m in marks if m.topic), Counter(m.topic for m in marks if m.topic and m.verdict == WRONG)
    weak = [t for t in n if bad[t] and (bad[t] >= 2 or bad[t] * 2 >= n[t])]
    solid = [t for t in n if not bad[t] and n[t] >= 2]
    slip = [t for t in n if bad[t] and t not in weak]
    notes(d, s, solid, weak, {t: next((a["leads"].get(m.n) or a["leads"].get(str(m.n)) or "" for m in marks if m.topic == t and m.verdict == WRONG), "") for t in weak})
    if a["doc"] != "Eval":
        return
    if a.get("cover", True) and a["taught"]:
        d.do_cover({"op": "cover", "student": name, "ids": a["taught"], "sheet": a["date"]})
    keep = [t for t in weak if t in cat.topics]
    if keep:  # taught, but not there yet: first thing next time
        for e in s.get("subjects") or [s]:
            on = {t for m in d._entry_maps(e) for t in cat.maps[m].topic_ids()}
            mine = [t for t in keep if t in on] if s.get("subjects") else keep
            if mine:
                d._front(s, e, mine)
                e["coverNextSession"] = e["coverNextSession"][: max(5, len(mine))]
                d._want_refill(s, e, n=max(4, len(mine) + 2))
    if s.get("hw") and a.get("homework", True):
        homework(d, s, a, marks, weak, slip, [t for t in n if t not in weak + slip])


def notes(d, s: dict, solid: list[str], weak: list[str], leads: dict[str, str]) -> None:
    """Strengths and weaknesses stay a snapshot: the app rewrites its own lines and drops a weakness that's gone."""
    cat = d.cat
    name = lambda t: f"{t} {cat.topics[t].title}"  # noqa: E731
    first = lambda t: next((e["subject"] + ": " for e in s.get("subjects") or [] if any(t in cat.maps[m].topic_ids() for m in d._entry_maps(e))), "")  # noqa: E731
    st, wk = s.setdefault("strengths", []), s.setdefault("weaknesses", [])
    gone = []
    for ln in list(wk):
        ids = [t for t in re.findall(r"\b[A-Z][A-Z0-9]*(?:\.\d+)+\b", ln) if t in cat.topics]
        if len(set(ids)) == 1 and ids[0] in solid + weak:
            wk.remove(ln)
            if ids[0] in solid:
                gone.append(ln)
    for t in weak:
        wk.append(f"{first(t)}{SHAKY}{name(t)}" + (f" ({leads[t]})" if leads.get(t) else ""))
    mine = [ln for ln in wk if _own(ln, SHAKY)]
    for ln in mine[:-4]:  # the newest four
        wk.remove(ln)
    by: dict[str, list[str]] = {}
    for t in solid:
        by.setdefault(first(t), []).append(name(t))
    for ln in list(st):
        old = _own(ln, SOLID)
        if old is None:
            continue
        pre = ln[: ln.index(SOLID)]
        left = [x for x in old.split("; ") if x.split(" ")[0] not in weak and x not in by.get(pre, [])]
        st.remove(ln)
        if left:
            by.setdefault(pre, []).extend(left)
    for pre, xs in by.items():
        st.append(f"{pre}{SOLID}{'; '.join(xs[:5])}")
    said = (["solid on " + ", ".join(cat.topics[t].title for t in solid)] if solid else []) + (["shaky on " + ", ".join(cat.topics[t].title for t in weak)] if weak else [])
    if said:
        d.out.append(f"**Noted for {s['name']}:** {'; '.join(said)}." + (f" Took off the weaknesses: {'; '.join(gone)}." if gone else ""))


def homework(d, s: dict, a: dict, marks: list[Mark], weak: list[str], slip: list[str], rest: list[str]) -> None:
    """As long as the eval, half again when something was missed, weighted to what was."""
    day = a["date"]
    if d.papers.get(s["name"], day, "Homework"):
        d.out.append(f"{s['name']} already has homework from that day, so I left it as it is.")
        return
    total = -(-3 * len(marks) // 2)
    w = {t: 3 for t in weak} | {t: 2 for t in slip} | {t: 1 for t in rest}
    if not w:
        return
    level = 3 if not weak and not slip else 0
    raw = {t: total * k / sum(w.values()) for t, k in w.items()}
    ns = {t: max(1, int(x)) for t, x in raw.items()}
    for t in sorted(raw, key=lambda t: ns[t] - raw[t])[: max(0, total - sum(ns.values()))]:
        ns[t] += 1
    d.papers.do({"op": "paper", "do": "make", "doc": "Homework", "student": s["name"], "date": day, "total": sum(ns.values()),
                 "parts": [{"topics": [t], "n": k, "level": level, "label": d.cat.topics[t].title} for t, k in ns.items() if t in d.cat.topics]})
