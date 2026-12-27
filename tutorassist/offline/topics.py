"""Words → topic ids, on one student's maps."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .. import maps
from ..maps import Catalog, _norm, _words

# Short forms tutors type → the words titles use.
SYNONYMS = {
    "trig": "trigonometric", "log": "logarithm", "logs": "logarithm", "ln": "logarithm", "quad": "quadratic",
    "poly": "polynomial", "exp": "exponential", "expo": "exponential", "deriv": "derivative", "antideriv": "antiderivative",
    "integral": "integration", "diffeq": "differential", "pemdas": "operation", "bouyancy": "buoyancy", "bernoullis": "bernoulli",
    "multiply": "multiplication", "multiplying": "multiplication", "divide": "division", "dividing": "division",
    "add": "addition", "adding": "addition", "subtract": "subtraction", "subtracting": "subtraction",
    "negative": "integer", "harmonic": "harmonic", "lram": "riemann", "rram": "riemann", "mram": "riemann",
    "washer": "washer", "ftc": "fundamental",
}
ABBREVIATIONS = {"rrt": "rational zeros", "rational root theorem": "rational zeros", "ivt": "intermediate value theorem", "evt": "extreme value theorem",
                 "mvt": "mean value theorem", "shm": "simple harmonic motion", "sohcahtoa": "trigonometric ratios", "rref": "augmented matrices",
                 "l'hopital": "l'hôpital", "lhopital": "l'hôpital", "riemann sum": "riemann sums", "fbd": "free-body diagrams", "fbds": "free-body diagrams"}
_ABBR = re.compile(r"(?<![a-z])(?:" + "|".join(sorted(map(re.escape, ABBREVIATIONS), key=len, reverse=True)) + r")(?![a-z])", re.I)
_FILL = {"question", "questions", "problem", "problems", "topic", "topics", "concept", "concepts", "stuff", "basics", "basic",
         "review", "some", "more", "thing", "things", "method", "methods", "content", "section", "sections", "lesson", "lessons",
         "unit", "chapter", "part", "whole", "entire", "little", "bit", "general", "intro", "introduction", "his", "her", "their",
         "he", "she", "they", "we", "our", "my", "calc", "last", "session", "from", "today", "about", "etc", "also", "all"}
_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "couple": 2, "few": 3}
_ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
        "1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "6th": 6, "7th": 7, "8th": 8}
# Words that don't tell topics apart: "inverses" means "Inverse Functions".
_GENERIC = {"function", "equation", "solving", "using", "with", "their", "introduction", "basic", "expression"}
HEAD_RE = re.compile(r"^\s*(?:Problem|Question|Section|Part)\s+(\d+)\s*[.:)]\s*(.*)$", re.I)
SEC_RE = re.compile(r"(?:§+\s*|\bsections?\s+|\bsubsections?\s+)?\b(\d{1,2})\s*[.\-–]\s*(\d{1,2})\b(?!\s*[.\-–]\s*\d)")


class Ask(Exception):
    """The words fit more than one thing: a question for the tutor."""

    def __init__(self, question: str, options: list[dict], key: str, multi: bool = True):
        super().__init__(question)
        self.question, self.options, self.key, self.multi = question, options, key, multi


class Unknown(Exception):
    """Nothing on the student's maps fits these words."""


class Unclear(Unknown):
    """Something else is missing; the text is the whole reason."""


@dataclass
class Sheet:
    """A session's guided worksheet, as topics."""
    date: str
    items: list[tuple[int, str, list[str]]] = field(default_factory=list)  # (problem number, heading, topic ids)

    @property
    def ids(self) -> list[str]:
        return list(dict.fromkeys(t for _, _, ids in self.items for t in ids))

    @property
    def unmatched(self) -> list[str]:
        return [h for _, h, ids in self.items if not ids and not re.search(r"(equation|theorem|formula)s?\s+(page|sheet)", h, re.I)]


def number(word: str) -> int | None:
    w = word.lower().strip()
    return int(w) if w.isdigit() else _NUM.get(w)


def _tokens(text: str) -> list[str]:
    out = []
    text = re.sub(r"\|\s*x\s*\|", " absolute value ", text)
    text = re.sub(r"\bunit circle\b", "unitcircle", text, flags=re.I)  # not a unit about circles
    text = _ABBR.sub(lambda m: ABBREVIATIONS[m.group(0).lower()], text)
    for w in _words(text):
        w = SYNONYMS.get(w, w)
        if w not in out:
            out.append(w)
    return out


def _same(a: str, b: str) -> bool:
    """'trigonometric' ~ 'trigonometry', 'integration' ~ 'integrating', 'oscillation' ~ 'oscillator'."""
    if a == b:
        return True
    n = min(len(a), len(b))
    if n < 5 or a.isdigit() or b.isdigit():
        return False
    k = 0
    while k < n and a[k] == b[k]:
        k += 1
    return k >= 5 and k >= 0.7 * n and k >= 0.55 * max(len(a), len(b))


def _hit(tok: str, words: list[str]) -> bool:
    return any(_same(tok, w) for w in words)


class Finder:
    """Topic lookup for one student: their maps first, what's queued favored."""

    def __init__(self, cat: Catalog, student: dict, ws: Path, subject: str | None = None):
        self.cat, self.student, self.ws, self.subject = cat, student, ws, subject
        ents = maps.subject_entries(student)
        if subject:
            ents = [e for e in ents if e["subject"].lower() == subject.lower()] or ents
        self.entries = ents
        self.map_ids = list(dict.fromkeys(m for e in ents for m in maps.maps_for_subject(cat, e)))
        self.pool = list(dict.fromkeys(t for m in self.map_ids for t in cat.maps[m].topic_ids() if t in cat.topics))
        self.queue = [t for e in ents for q in e["coverNextSession"] for t in maps.resolve(cat, q)]
        self.covered = set(student.get("covered") or [])
        self._docs: dict[str, tuple] = {}
        self._unit_of: dict[str, str] = {}
        for m in self.map_ids:
            for u in cat.maps[m].units:
                for t in u["topics"]:
                    self._unit_of.setdefault(t, u["title"])

    def upcoming(self, n: int) -> list[str]:
        """The next n topics on their maps that aren't covered."""
        out: list[str] = []
        for t in self.pool:
            if len(out) < n and t not in self.covered:
                out.append(t)
        return out

    # ------------------------------------------------------------------ scoring
    def _doc(self, tid: str) -> tuple:
        if tid not in self._docs:
            t = self.cat.topics[tid]
            self._docs[tid] = (_tokens(t.title), [_tokens(a) for a in t.aliases], _tokens(t.summary),
                               _tokens(self._unit_of.get(tid, "")))
        return self._docs[tid]

    def score(self, q: list[str], tid: str) -> tuple[float, bool]:
        """(how well the topic fits, whether every word is in its title or one alias)."""
        title, aliases, body, unit = self._doc(tid)
        alias = [w for a in aliases for w in a]
        s = 0.0
        for w in q:
            s += 1.0 if _hit(w, title) else 0.95 if _hit(w, alias) else 0.45 if _hit(w, body) else 0.3 if _hit(w, unit) else 0
        s /= len(q)
        full = all(_hit(w, title) for w in q) or any(all(_hit(w, a) for w in q) for a in aliases)
        if full:  # how much of the title (or alias) the words account for
            frac = [sum(_hit(w, q) for w in title) / len(title)] if title and all(_hit(w, title) for w in q) else []
            frac += [sum(_hit(w, q) for w in a) / len(a) for a in aliases if a and all(_hit(w, a) for w in q)]
            s += 0.4 * max(frac)
            core = [w for w in title if w not in _GENERIC] or title
            if len(title) == len(q) and all(_hit(w, title) for w in q):
                s += 0.35  # these words are the title, not just an alias of something else
            elif len(core) == len([w for w in q if w not in _GENERIC]) and all(_hit(w, q) for w in core):
                s += 0.3
        return s + (0.12 if tid in self.queue else 0), full

    def rank(self, text: str, pool: list[str] | None = None) -> list[tuple[float, bool, str]]:
        q = [w for w in _tokens(text) if w not in _FILL]
        if not q:
            return []
        out = [(*self.score(q, t), t) for t in (self.pool if pool is None else pool)]
        return sorted((x for x in out if x[0] >= 0.45), key=lambda x: (-x[0], self.pool.index(x[2]) if x[2] in self.pool else 0))

    # ------------------------------------------------------------------ units, maps, sections
    def units(self) -> list[tuple[str, str, list[str]]]:
        """(map id, unit title, topic ids) for every unit on the student's maps."""
        return [(m, u["title"], [t for t in u["topics"] if t in self.cat.topics])
                for m in self.map_ids for u in self.cat.maps[m].units]

    def unit_number(self, n: int) -> list[tuple[str, list[str]]]:
        """'unit 6' on each of the student's maps: by the topics' own unit number, else by position."""
        out = []
        for m in self.map_ids:
            us = self.cat.maps[m].units
            own = [u for u in us if u["topics"] and sum(bool(re.match(rf"^[A-Z0-9]+\.{n}\.\d+$", t)) for t in u["topics"])
                   > len(u["topics"]) / 2]
            u = own[0] if own and m != "sat-math" else us[n - 1] if 0 < n <= len(us) and not own else None
            if u:
                out.append((f"{self.cat.maps[m].name}, unit {n}: {u['title']}", [t for t in u["topics"] if t in self.cat.topics]))
        return out

    def unit_named(self, text: str, exact: bool = False) -> tuple[str, list[str]] | None:
        q = [w for w in _tokens(text) if w not in _FILL]
        if not q:
            return None
        for m, title, ids in self.units():
            t = _tokens(title)
            if t and all(_hit(w, t) for w in q) and sum(_hit(w, q) for w in t) / len(t) >= (1 if exact else 0.75):
                return f"{self.cat.maps[m].name}: {title}", ids
        return None

    def map_named(self, text: str) -> str | None:
        """A course by name ('Calculus AB', 'precal'), whether or not the student follows it."""
        k = _norm(text).strip()
        k = re.sub(r"^(?:the|his|her|their|ap)\s+", "", k)
        names: dict[str, str] = {}
        for m in self.cat.maps.values():
            for s in [m.name, *m.subjects]:
                n = _norm(s).strip()
                names.setdefault(n, m.id)
                names.setdefault(re.sub(r"^ap ", "", n), m.id)
        if k in ("calc", "calculus", "ap calculus", "ap calc"):  # the calculus the student takes, if any
            mine = [m for m in self.map_ids if m.startswith("calculus")]
            return mine[0] if mine else "calculus-ab"
        return names.get(k)

    def _books(self, extra: str = "") -> list[str]:
        """Books to read a bare section number in, most likely first."""
        keys = [b for b in self.cat.books if b.lower() in extra.lower()]
        for b, d in self.cat.books.items():  # 'Demana, Calculus: Graphical…' → Demana-Calc
            author = b.split("-")[0]
            if b not in keys and re.search(rf"\b{re.escape(author)}\b", extra, re.I):
                words = [w for w in _words(d.get("title", "")) if len(w) > 3]
                near = extra.lower()[extra.lower().find(author.lower()):][:90]
                rivals = [x for x in self.cat.books if x.split("-")[0] == author]
                if len(rivals) == 1 or sum(w in _words(near) for w in words) >= max(
                        sum(w in _words(near) for w in [y for y in _words(self.cat.books[x].get("title", "")) if len(y) > 3])
                        for x in rivals):
                    keys.append(b)
        if self.student.get("textbook"):
            keys.append(self.student["textbook"].split()[0])
        if not extra:
            for e in self.entries:
                keys += [b for q in e["coverNextSession"] for b in self.cat.books if f"({b} " in q or q.startswith(b + " ")]
            for m in self.map_ids:
                keys += list(self.cat.maps[m].books)
        return [k for k in dict.fromkeys(keys) if k in self.cat.books]

    def _agree(self, a: str, b: str) -> float:
        """How much two titles say the same (0–1), by shared words."""
        x = [w for w in _tokens(a) if w not in _FILL]
        y = [w for w in _tokens(b) if w not in _FILL]
        if not x or not y:
            return 0.0
        return max(sum(_hit(w, y) for w in x) / len(x), sum(_hit(w, x) for w in y) / len(y))

    def _same(self, title: str, tid: str) -> bool:
        return _tokens(title) == _tokens(self.cat.topics[tid].title)

    def _cited(self, match, books: list[str], title: str) -> list[str]:
        """Topics of the section `match` accepts, in the book whose own title for it fits the heading.

        A number alone isn't enough (every book has a §9.4), so the titles must agree."""
        best: tuple[float, list[str]] = (0.0, [])
        for i, b in enumerate(dict.fromkeys([*books, *self.cat.books])):
            for s in self.cat.books[b].get("sections", []):
                if not match(s):
                    continue
                known = [t for t in s.get("topics", []) if t in self.cat.topics]
                ids = [t for t in known if t in self.pool] or known
                fit = max([self._agree(title, s.get("title", "")), *(self._agree(title, self.cat.topics[t].title) for t in ids)], default=0)
                fit += 0.15 if b in books else 0
                if ids and fit > best[0]:
                    best = (fit, ids)
        if best[0] < 0.6:
            return []
        return self._closest(best[1], title) if len(best[1]) > 1 else best[1]

    def section(self, num: str, books: list[str]) -> list[tuple[str, list[str]]]:
        """[(cite and title, topic ids)] for a bare section number in each of `books` that has it."""
        want = re.sub(r"[.\-–]", ".", num)
        out = []
        for b in books:
            for s in self.cat.books[b].get("sections", []):
                if re.sub(r"[.\-–]", ".", str(s.get("num", ""))) == want:
                    ids = [t for t in s.get("topics", []) if t in self.pool]
                    if ids:
                        out.append((f"{s['cite']}: {s.get('title', '')}", ids))
        return out

    def _closest(self, ids: list[str], title: str) -> list[str]:
        if ":" in title:  # "Volumes: Washer Cross Sections": what comes after the colon tells the section's topics apart
            tail = [w for w in _tokens(title.rsplit(":", 1)[1]) if w not in _FILL]
            hits = [{t for t in ids if _hit(w, _tokens(self.cat.topics[t].title))} for w in tail]
            votes = {t: sum(1 / len(h) for h in hits if t in h and len(h) < len(ids)) for t in ids}  # a rare word says more
            top = [t for t in ids if votes[t] == max(votes.values())]
            if len(top) == 1:
                return top
        q = [w for w in _tokens(title) if w not in _FILL]
        if not q:
            return ids
        sc = {t: self.score(q, t)[0] for t in ids}
        top = max(sc.values())
        return [t for t in ids if sc[t] >= max(0.4, top - 0.12)] or ids

    # ------------------------------------------------------------------ worksheets
    def sheet(self, date: str) -> Sheet | None:
        """The topics on this student's guided worksheet for a date."""
        f = self.ws / ".work" / "sources" / date / f"{self.student['name']}_Guided.txt"
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except OSError:
            return None
        sub = next((ln for ln in lines[1:4] if ln.strip() and not ln.startswith("[")), "")
        books = self._books(sub)
        sh = Sheet(date)
        for ln in lines:
            if re.match(r"^\s*answer key\s*$", ln, re.I):
                break
            m = HEAD_RE.match(ln)
            if m:
                head = re.sub(r"[*_$]", "", m.group(2)).strip()
                sh.items.append((int(m.group(1)), head, self._heading(head, books)))
        return sh if sh.items else None

    def _heading(self, head: str, books: list[str]) -> list[str]:
        if re.search(r"(equation|theorem|formula)s?\s+(page|sheet)", head, re.I):
            return []
        m = maps.LEADING_ID_RE.match(head)
        if m and m.group(1) in self.cat.topics:
            return [m.group(1)]
        head = re.sub(r"\s*\((?:AP )?(?:physics|calculus|calc|precalc\w*|algebra|geometry)[^)]*\)\s*$|^(?:AP )?(?:physics|calculus|calc)(?: \w{1,2})?\s*:\s*", "", head, flags=re.I)
        title = re.sub(r"^(?:§+\s*[\d.\-–]+(?:\s*(?:and|,|–|-)\s*§*\s*[\d.\-–]+)*|Ch(?:\.|apter)?\s*\d+(?:\s*(?:L\.?|Lesson)\s*[\d–-]+)?|Lesson\s+\d+)\s*[:.]?\s*",
                       "", head, flags=re.I)
        r = self.rank(title)
        if r and self._same(title, r[0][2]) and not (len(r) > 1 and self._same(title, r[1][2])):
            return [r[0][2]]  # the heading is a topic's title: no section number beats that
        ids: list[str] = []
        if head.startswith("§"):
            for x, y in SEC_RE.findall(head[: len(head) - len(title)] or head):
                want = f"{x}.{y}"
                ids += [t for t in self._cited(lambda s: re.sub(r"[.\-–]", ".", str(s.get("num", ""))) == want, books, title) if t not in ids]
        cm = re.match(r"^Ch(?:\.|apter)?\s*(\d+)\s*(?:L\.?|Lesson)\s*(\d+)", head, re.I)
        if cm and not ids:
            end = f"ch. {cm.group(1)} l. {cm.group(2)}"
            ids = self._cited(lambda s: maps._cite_key(s.get("cite", "")).endswith(end), books, title)
        if ids:
            return ids
        halves = [h for h in re.split(r"\s*[:–—(]\s*", title) if h.strip()][:2]  # the whole heading, then its narrower half, then the other
        for part in dict.fromkeys([title, *(h for h in reversed(halves) if not re.search(r"\breview\b", h, re.I))]):
            if re.search(r"\b(?:physics|calc\w*|algebra)\s+review\b", part, re.I):
                continue  # "Physics Review: Kinematics" is about kinematics, not about physics
            r = self.rank(part)
            if r and r[0][1] and (len(r) == 1 or r[0][0] - r[1][0] >= 0.08 or not r[1][1]):
                return [r[0][2]]
            if r and r[0][0] >= 0.8 and (len(r) == 1 or r[0][0] - r[1][0] >= 0.15):
                return [r[0][2]]
            r = self.rank(part, list(self.cat.topics))  # another course: only an exact title
            if r and r[0][0] >= 1.6:
                return [r[0][2]]
        return []

    def sheet_dates(self) -> list[str]:
        root = self.ws / ".work" / "sources"
        return sorted((p.parent.name for p in root.glob(f"*/{self.student['name']}_Guided.txt")), reverse=True)

    # ------------------------------------------------------------------ phrases
    def named(self, phrase: str, answers: dict, *, group: bool = True, what: str = "") -> list[str]:
        """Topics a phrase names. Raises Ask when it fits several, Unknown when it fits none.

        `group`: a phrase naming a whole unit means all of its topics."""
        phrase = phrase.strip(" .,:;\"'")
        key = _norm(phrase).strip()
        if key in answers:
            return list(answers[key])
        m = maps.LEADING_ID_RE.match(phrase.upper())
        if m and m.group(1) in self.cat.topics:
            return [m.group(1)]
        um = re.search(r"\bunits?\s+(\d+)(?:\s*(?:-|–|to|through|thru|and|&)\s*(\d+))?", key)
        if um:
            a, b = int(um.group(1)), int(um.group(2) or um.group(1))
            rest = (key[: um.start()] + key[um.end():]).strip()
            opts = [self.unit_number(n) for n in range(a, b + 1)]
            if not all(opts):
                raise Unknown(f"unit {a}" if a == b else f"units {a}–{b}")
            if any(len(o) > 1 for o in opts):
                mid = self.map_named(re.sub(r"\b(of|in|from|for)\b", "", rest).strip()) if rest else None
                if mid:
                    nm = self.cat.maps[mid].name + ","
                    opts = [[x for x in o if x[0].startswith(nm)] or o for o in opts]
                if any(len(o) > 1 for o in opts):
                    names = [x[0] for x in opts[0]]
                    raise Ask(f"Which unit {a}?", [{"label": n, "ids": [t for o in opts for t in o[i][1]]} for i, n in enumerate(names)],
                              key, multi=False)
            return list(dict.fromkeys(t for o in opts for t in o[0][1]))
        secs = SEC_RE.findall(phrase)
        if secs and not re.sub(r"[\d.\-–§,\s]|\b(and|sections?|subsections?|the|to|through)\b", "", phrase, flags=re.I):
            ids: list[str] = []
            for a, b in secs:
                got = self._recent_section(f"{a}.{b}")
                if not got:
                    k = f"§{a}.{b}"
                    if k in answers:
                        got = list(answers[k])
                    else:
                        opts = self.section(f"{a}-{b}", self._books())
                        if not opts:
                            raise Unknown(f"section {a}.{b}")
                        if len(opts) > 1:
                            raise Ask(f"Which {a}.{b}?", [{"label": x, "ids": y} for x, y in opts[:6]], k, multi=False)
                        got = opts[0][1]
                ids += [t for t in got if t not in ids]
            return ids
        r = self.rank(phrase)
        unit = self.unit_named(phrase) if group else None
        if unit and self.unit_named(phrase, exact=True) and not (r and r[0][0] >= 1.7):
            return list(unit[1])  # "fluids" is the unit Fluids, not a topic that mentions them
        full = [x for x in r if x[1]]
        if full and full[0][0] >= 1.3 and (len(full) == 1 or full[0][0] - full[1][0] >= 0.1):
            return [full[0][2]]  # the words are (nearly) the whole title
        if unit:
            return list(unit[1])
        if full and (len(full) == 1 or full[0][0] - full[1][0] >= 0.25):
            return [full[0][2]]
        parts = [p for p in re.split(r"\s*(?:,|;|\band\b|&|\bthen\b|\bplus\b|/)\s*", phrase) if p.strip()]
        if len(parts) > 1 and not (len(full) and full[0][0] >= 1.2):
            ids = []
            for p in parts:
                if not [w for w in _tokens(p) if w not in _FILL]:
                    continue
                ids += [t for t in self.named(p, answers, group=group, what=what) if t not in ids]
            if ids:
                return ids
        cands = full[:6] or [x for x in r if x[0] >= max(0.6, (r[0][0] if r else 0) - 0.15)][:4]
        if not cands:
            raise Unknown(phrase)
        if len(cands) == 1 and cands[0][1]:
            return [cands[0][2]]
        if len(cands) == 1:
            t = cands[0][2]
            raise Ask(f"By “{phrase}”, do you mean {t} {self.cat.topics[t].title}?", [{"label": "Yes", "ids": [t]}, {"label": "No", "ids": []}], key, multi=False)
        opts = [{"label": f"{t} {self.cat.topics[t].title}", "ids": [t]} for _, _, t in cands]
        raise Ask(f"Which topic is “{phrase}”?" if not what else what.format(phrase), opts, key)

    def _recent_section(self, num: str) -> list[str]:
        """A section number as this student's latest worksheets used it."""
        for d in self.sheet_dates()[:8]:
            sh = self.sheet(d)
            ids = [t for _, h, ts in (sh.items if sh else []) if h.startswith("§") and num in [f"{a}.{b}" for a, b in SEC_RE.findall(h.split(" ", 1)[0])] for t in ts]
            if ids:
                return list(dict.fromkeys(ids))
        return []

    def _subtitle(self, date: str) -> str:
        try:
            lines = (self.ws / ".work" / "sources" / date / f"{self.student['name']}_Guided.txt").read_text(encoding="utf-8").splitlines()
        except OSError:
            return ""
        return next((ln for ln in lines[1:4] if ln.strip() and not ln.startswith("[")), "")
