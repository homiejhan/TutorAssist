"""Reads what a tutor asks for about documents, by rules.

    "Create a 25 question homework. 5 on inverses, 5 on radicals, the rest past content"
    "Make the eval shorter"   "Remove question 9 and add 2 more like problem 8"

``Reader`` hangs off the message parser (understand.Parser) and turns such clauses into paper
actions: ``{"op": "paper", "student", "doc", "do", "parts", "total", "nums", …}``. A paper can
be undone and remade, so where a phrase fits several topics the reader uses them all instead
of asking; what it can't place at all it leaves for the model or for Claude.
"""
from __future__ import annotations

import re

from . import drills, papers
from .topics import _NUM, Ask, Unclear, Unknown, number

DOCS = {"Homework": r"\b(?:home\s?works?|hw)\b", "Eval": r"\b(?:evals?|evaluations?|evalutions?|quiz(?:zes)?)\b",
        "Guided": r"\b(?:guided(?:\s+work\s?sheets?)?|guide\s?sheets?|work\s?sheets?)\b"}
_ANY = "|".join(DOCS.values())
QN = r"(?:questions?|quesitons?|quesitosn|problems?|ones|exercises)"
_NUMW = r"\d{1,3}|" + "|".join(k for k in _NUM if k != "one") + r"|one|eleven|twelve|fifteen|twenty|thirty"
_WORDNUM = {**_NUM, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "a": 1, "an": 1}
CREATE = (r"^(?:(?:create|creat|make|generate|write|build|prepare|put together|draft|remake|redo|re-do|regenerate|refresh|replace|change|update|rewrite|need|want|do|have|give|get|send)\b|"
          r"(?:a |another |new |an? )?(?:short |quick |new |different )*(?:\d+[- ]question )?(?:homework|eval|evaluation|quiz|guided|worksheet)\b)")
NEXT = r"(?:the )?(?:next|new|upcoming|following) (?:\w+ )?(?:topics?|content|concepts?|material|sections?|toppics?|ones|things?)|what(?:'s| is| comes) (?:next|new)|whats next"
SESSION = (r"(?:(?:all |on |of )*(?:these|this|those|that|it|them|today'?s?|todays|the current|current|the same|same|the)\b ?(?:exact |same |new |main )*(?:topics?|content|contents|concepts?|material|session|lesson|stuff|"
           r"sections?|subjects?|worksheet|problem topics?|things?)?(?: (?:from |for |of )?(?:today|this session|the session|the guided worksheet|we (?:did|covered|have)(?: today)?|covered(?: today)?))?"
           r"|what (?:was|we|we've|we have|is|i) (?:covered|did|done|cover|covering|learned|went over)(?: in session)?(?: today| this session)?|today)")
PAST = (r"(?:a |some |the |other |a few |a blend of |a mix of |a majority of |majority of |more |all |any |various )*(?:past|previous|prior|older|old|earlier|before|last few) ?"
        r"(?:\w+ )?(?:topics?|content|concepts?|material|sessions?|lessons?|things?|stuff|homeworks?|worksheets?|questions?|ones|sections?)?(?: (?:or|and) (?:past |previous )?(?:topics?|content|concepts?|homeworks?|sessions?))?"
        r"|(?:cumulative |mixed |general |complete |full |overall |comprehensive )+review(?: (?:of everything|up to (?:this|that|now)\b.*))?|review|everything(?: (?:so far|up to (?:this|now)\b.*|we've covered|covered))?")
HARD = r"\b(?:hard(?:er|est)?|difficult|complexity|difficulty|challeng\w+|tough(?:er)?|complex|compelx|complicated|advanced|higher(?:[- ]level)? (?:difficulty|complexity)|high(?:er)? difficulty|sat[- ](?:level|styled?)|later[- ]stage)\b"
EASY = r"\b(?:eas(?:y|ier|iest)|simple|simpler|basic|quick|short|warm[- ]?up|fast|straightforward)\b"
WORDP = r"\bword[- ](?:problems?|questions?)|\bstory problems?|\breal[- ](?:world|life)\b|\bapplication (?:problems?|questions?)"
EXAMPLES = r"step[- ]by[- ]steps?|worked examples?|guided steps|pre-?solved|show (?:the )?steps|with (?:an? )?examples?|guide (?:for|at|before)|examples? (?:first|before)"
EQS = r"\b(?:equation|formula)s?\s?(?:sheet|page)|\ball (?:of )?(?:the )?(?:equations|formulas)|(?:equations|formulas) (?:needed|at the (?:start|beginning|top)|first|on the first page)|every equation"
JUNK = (r"\b(?:(?:that|it)'s|between|aim|about|around|roughly|approximately|maybe|perhaps|probably|like|just|only|also|please|at least|up to|a total of|total(?: of)?|in total|or so|ish|now|instead|each|per|section|for now|total question count|"
        r"different|various|new|fresh|extra|additional|more|another|other|others|similar|practice|review|for practice|for (?:him|her|them)(?: to do)?|there|should|be|is|are|the|a|an|some|of|with|and|then|or|that|which|based|questions?|"
        r"quesitons?|problems?|ones?|testing|test|tests|asking|ask|asks|covering|cover|covers|covered|on|about|for|from|in|involving|using|include|includes|including|finding|find|focus(?:ing|es)?|relating|related|to|at|end|beginning|start|first|last|"
        r"current|existing|already|relevant|finds|over|anything|bunch|goes?|covers|along|well|length|count|making|make|sure|it|its|few|couple|good|nice|numbers?|number|most|majority|rest|remaining|these|topics?|content|format|following|type|types|kind|kinds|slightly|little|bit|but|not|too|very|really|long|length|quick|easy|hard|simple)\b")


MORE_PAST = r"\b(?:past|previous|prior|older|old|earlier|other|homeworks?|topics?|content|concepts?|sessions?|lessons?|refreshed|refresh|stay|fresh|blend|mix|majority|worksheets?|material)\b"
AVOID = r"[,;(]?\s*\b(?:(?:explicitly|just|but) )*(?:avoid(?:ing)?|except(?: for)?|excluding|but (?:not|no)|(?:with )?no questions (?:on|about)|not including|leave out|leaving out)\s+([^,;()]+?)(?=[,;()]| from\b| and (?:make|keep|include)\b|$)"


class Reader:
    def __init__(self, parser):
        self.p = parser
        self.now: list[dict] | None = None  # "I'm covering X": what "this" is about from then on
        self.listing = False                # "…with the following": the next lines are topics
        self.cur: dict | None = None        # the paper this message is about so far
        self.nums: list[int] = []           # problems the last clause named

    # ------------------------------------------------------------------ small readers
    def docs(self, low: str) -> list[str]:
        hits = [(m.start(), k) for k, pat in DOCS.items() if (m := re.search(pat, low))]
        return [k for _, k in sorted(hits)]

    def target(self, low: str, *, counted: bool = False) -> str | None:
        """Which paper a change is about: named, the one this message made, the one on screen, or the newest."""
        d = self.docs(low)
        if d:
            return d[0]
        if self.cur:
            return self.cur["doc"]
        m = re.search(r"_(Guided|Eval|Homework)(?:_Answers)?\.(?:pdf|txt)$", self.p.ctx.document or "")
        there = self.existing()
        for k in (m.group(1) if m else None, self.p.ctx.last_doc, *there):
            if k and (k in there or not there) and not (counted and k == "Guided" and len(there) > 1):
                return k
        return None

    def existing(self) -> list[str]:
        """The papers this session has, newest first."""
        try:
            name = self._name()
        except (Ask, Unknown):
            return []
        day = self.p.ctx.date or self.p.ctx.now.date().isoformat()
        root = self.p.ctx.ws / ".work" / "sources" / day
        fs = [(root / f"{name}_{k}.txt", k) for k in DOCS]
        return [k for f, k in sorted((x for x in fs if x[0].exists()), key=lambda x: -x[0].stat().st_mtime)]

    @staticmethod
    def count(low: str) -> int | None:
        """'25 question homework', '8-12 questions', 'about 80 questions long', 'keep it to 30'."""
        m = re.search(rf"(?<![\w.])({_NUMW})(?:\s*(?:-|–|to)\s*(\d+))?\s*(?:ish)?[- ]*(?:\w+[- ]){{0,3}}?{QN}\b", low) or re.search(
            rf"\b(?:to|around|about|roughly|just|only|keep it|make it|length of|count of|total of)\s+(?:around |about |at |to )?({_NUMW})(?:\s*(?:-|–|to)\s*(\d+))?(?:ish)?\b(?!\s*(?:page|section|part|min|hour))", low)
        if not m:
            return None
        a = _WORDNUM.get(m.group(1)) or int(m.group(1))
        return round((a + int(m.group(2))) / 2) if m.group(2) and int(m.group(2)) > a else a

    @staticmethod
    def numbers(low: str) -> list[int]:
        """'questions 4 and 7-9' → [4, 7, 8, 9]"""
        out: list[int] = []
        for m in re.finditer(r"(?:\b(?:questions?|quesitons?|problems?|numbers?|nos?\.?|exercises?)(?: number)?|\b(?:question|quesiton|problem) on|#)\s*#?(\d{1,3}(?:(?:\s*(?:,\s*(?:and\s+)?|and|&|-|–|to|through)\s*)#?\d{1,3})*)(?!\.\d|\s*(?:questions?|problems?|more))", low):
            for a, b in re.findall(r"(\d{1,3})(?:\s*(?:-|–|to|through)\s*(\d{1,3}))?", m.group(1)):
                out += range(int(a), int(b or a) + 1)
        return list(dict.fromkeys(n for n in out if n))

    @staticmethod
    def flavor(low: str) -> tuple[int, bool]:
        level = 3 if re.search(HARD, low) else 1 if re.search(EASY, low) else 0
        return level, bool(re.search(WORDP, low))

    # ------------------------------------------------------------------ what it's about
    def topics(self, phrase: str, name: str, *, n: int = 0) -> list[dict]:
        """Parts for a phrase like 'inverses and domains of radicals'. Raises Unknown."""
        f = self.p.finder(name)
        level, word = self.flavor(phrase)
        p = re.sub(WORDP, " ", phrase.lower())
        p = re.sub(r"\((?:[^()]*)\)|\bat the (?:very )?(?:beginning|start|end|top|bottom)\b|\blike (?:before|last time|previously|always|usual)\b|\bfrom (?:calc(?:ulus)?(?: [ab]c?)?|algebra (?:1|2|i|ii)|geometry|physics|pre-?calc\w*)\b", " ", p)
        p = re.sub(r"\b(?:from |of |in )?(?:last|this) (?:session|week|time|class)\b|\btoo\b|\bas well\b|\b(?:for|with) \{name\}|\{name\}(?:'s)?", " ", p)
        got = self.p._ordinal(re.sub(r"^\W*(?:only |just |on |about |of )*", "", p).strip(), name) if re.search(r"\b(?:first|last|second|third)\b", p) else None
        if got:
            return [{"level": level, "word": word, "n": n, "drill": "", "topics": got, "label": ""}]
        p = re.sub(rf"^(?:{JUNK}|[\s,.:;\-])+(?=\S)", " ", p) if not re.fullmatch(rf"\s*(?:{SESSION}|{PAST}|{NEXT})\s*", p.strip(" .,:;")) else p
        p = re.sub(r"\s+", " ", p).strip(" .,:;-")
        base = {"level": level, "word": word, "n": n, "drill": "", "topics": []}
        if not p or re.fullmatch(SESSION, p) or not re.sub(rf"{JUNK}|{HARD}|{EASY}|[\s,.:;\-]", "", p):
            if self.now:
                return [{**base, **{k: v for k, v in x.items() if k in ("topics", "drill", "label")}} for x in self.now]
            return [{**base, "topics": self.session(name), "label": "today's topics"}]
        if re.fullmatch(NEXT, p):
            return [{**base, "topics": f.upcoming(4), "label": "what's next"}]
        if re.fullmatch(PAST, p) or re.search(r"\b(?:past|previous|prior|older|earlier)\b", p) and not re.sub(rf"{MORE_PAST}|{JUNK}|[\s,.\-]", "", re.sub(r"\bfrom (?:later|early|earlier|the)\b.*", "", p)):
            return [{**base, "topics": self.past(name), "label": "past topics"}]
        m = re.match(r"^(?:every|each|all(?: the)?) units?(?: (?:in|of|from) (.+))?$", p)
        if m:
            mid = f.map_named(m.group(1)) if m.group(1) else f.map_ids[0]
            if not mid:
                raise Unknown(p)
            return [{**base, "topics": [t for t in u["topics"] if t in self.p.cat.topics], "label": u["title"]} for u in self.p.cat.maps[mid].units]
        ch = self.chapter(p, name)
        if ch:
            return [{**base, "topics": ch, "label": p}]
        d = drills.exactly(p)
        whole = None
        try:
            whole = f.named(p, {})
        except Ask as a:
            whole = [t for o in a.options[:4] for t in o["ids"]]
            if d:
                whole = None
        except Unknown:
            pass
        quick = bool(re.search(r"\bquick\b|\bfast\b|\barithmetic\b|\boperations?\b", phrase.lower()))
        if d and (whole is None or quick or n >= 8 and set(whole) <= set(d.topics)):
            return [{**base, "drill": d.id, "label": d.name, "word": False}]
        if whole:
            return [{**base, "topics": whole, "label": p}]
        bits = [b for b in re.split(r"\s*(?:,|;|/|\band\b|\bor\b|&|\bplus\b|\balong with\b|\bas well as\b)\s*", p) if re.sub(rf"{JUNK}|\s", "", b)]
        if len(bits) > 1:
            out: list[dict] = []
            for k, b in enumerate(bits):
                got = self.topics(b, name)
                share = n // len(bits) + (k < n % len(bits)) if n else 0
                out += [{**g, "level": g["level"] or level, "word": g["word"] or word, "n": share if n else 0} for g in got[:1]] + got[1:]
            return [o for o in out if o["n"] or not n]
        try:
            ids = self.p._anywhere(p)  # another course's topic: fine on a worksheet
        except Unknown:
            m = re.match(r"^(.{4,}?)\s*(?:,|\busing\b|\bbased on\b|\bthat\b|\bwhere\b|\bso\b|\bwith\b|\bby\b|\bin order\b)", p)
            if not m:
                raise
            return self.topics(m.group(1), name, n=n)  # "unit circle using the 30-60-90 triangle"
        except Ask as a:
            ids = [t for o in a.options[:3] for t in o["ids"]]
        return [{**base, "topics": ids, "label": p}]

    def chapter(self, p: str, name: str) -> list[str]:
        m = re.search(r"\b(?:(early|late|end of|beginning of|rest of|first half of|second half of)\s+)?(?:the rest of )?ch(?:apter|\.)?s?\s*(\d+)(?:\s*(?:-|–|to|and|&)\s*(\d+))?", p)
        if not m or re.sub(rf"{re.escape(m.group(0))}|{JUNK}|[\s,.]|all|textbook|his|her", "", p):
            return []
        f = self.p.finder(name)
        lo, hi = int(m.group(2)), int(m.group(3) or m.group(2))
        for b in f._books(f._subtitle(f.sheet_dates()[0]) if f.sheet_dates() else ""):
            secs = [s for s in self.p.cat.books[b].get("sections", []) if str(s.get("chapter", "")).isdigit() and lo <= int(s["chapter"]) <= hi]
            ids = list(dict.fromkeys(t for s in secs for t in s.get("topics", []) if t in self.p.cat.topics))
            if ids:
                h = (len(ids) + 1) // 2
                return ids[:h] if m.group(1) in ("early", "beginning of", "first half of") else ids[-h:] if m.group(1) in ("late", "end of", "second half of") else ids
        return []

    def session(self, name: str) -> list[str]:
        sh = self.p.sheet(name)
        if sh and sh.ids:
            return sh.ids
        f = self.p.finder(name)
        got = f.queue[:3] or f.upcoming(3)
        if not got:
            raise Unclear("I can't tell which topics you mean")
        return got

    def past(self, name: str) -> list[str]:
        """Covered topics, the latest on the map first, today's left out."""
        f = self.p.finder(name)
        now = set(self.session(name)) if f.sheet_dates() or f.queue else set()
        order = [t for m in f.map_ids for t in self.p.cat.maps[m].topic_ids() if t in f.covered and t not in now]
        got = list(dict.fromkeys(order))[-24:][::-1]
        if not got:
            raise Unclear(f"nothing is checked off for {name} yet, so I don't know what's past")
        return got

    def parts(self, low: str, name: str) -> tuple[list[dict], int | None]:
        """'5 on inverses, 5 on radicals and 15 past ones' → parts, and a total if one is given."""
        t = re.sub(r"\b(\d+)\s*-\s*(\d+)(?= )", lambda m: str(round((int(m[1]) + int(m[2])) / 2)) if 0 < int(m[2]) - int(m[1]) <= 12 else m[0], low)
        t = re.sub(r"\b(\d+)\s*ish\b", r"\1", t)
        cut = re.compile(rf"(?<![\w.§:/\-])({_NUMW}|(?<!\d of )(?:all )?(?:the )(?:rest|others|remaining)(?! of (?:the )?(?:chapter|unit|section|book))(?: (?:of (?:it|them)|ones|questions?|problems?))?(?=\s+(?:(?:should|can|will) (?:be )?)?(?:reviewing|review|on|of|from|about|based|covering|finding|being|for)\b))(?![\w]|\.\d|:\d|/\d|\s*(?:pages?|sections?|sub-?sections?|minutes?|hours?|days?|weeks?|units?|digits?|topics?|concepts?|variables?|numbers? )|(?:\s*(?:-|–)\s*\d))")
        cuts = [m for m in cut.finditer(t) if not re.search(r"(?:units?|chapters?|sections?)[\s\d,&.\-–]*(?:and|to|or)?\s*$", t[: m.start()]) and not re.match(r"\s*(?:or|and|to|-)\s*\d+[- ]digit", t[m.end():]) and not (m.group(1) == "one" or re.search(r"(?:units?|chapters?|sections?|problems?|questions?|numbers?|#|step|part|like|algebra|physics|calc(?:ulus)?)\s*$", t[: m.start()]))]
        total = None
        out: list[dict] = []
        if not cuts:
            return ([], None)
        for k, m in enumerate(cuts):
            n = _WORDNUM.get(m.group(1)) or (int(m.group(1)) if m.group(1).isdigit() else 0)
            seg = t[m.end(): cuts[k + 1].start() if k + 1 < len(cuts) else len(t)]
            seg = re.sub(r"[\s,;]*(?:and|then|and then|, then|with|plus|also|maybe|about|around)*[\s,;]*$", "", seg)
            about = re.sub(rf"^[\s\-]*(?:(?:{EASY}|{HARD}|more|extra|new|other|total|practice|of the|but|slightly|review|different)[\s\-]*)*{QN}?\b", "", seg).strip(" -.,")
            if k == 0 and re.match(r"^\s*of (?:them|those|these)\b", seg) and re.sub(rf"{JUNK}|optional|[\s,.:;\-]", "", t[: m.start()]):
                about = re.sub(r"\boptional\b", "", t[: m.start()]).strip(" -,:")  # "Chapter 3 questions, 15 of them"
            prev = out or (self.cur or {}).get("parts") or []
            if re.search(r"\b(?:similar to|like|of the same as) (?:these|those|that|them|it)\b", about) and prev:
                out.append({**prev[-1], "n": n, "level": self.flavor(seg)[0]})
                continue
            of_doc = re.match(rf"^[\s\-]*(?:{QN})?[\s\-]*(?:long\b|total\b|in total\b|{_ANY})", seg)
            if n and (k == 0 and (of_doc or not re.sub(rf"{JUNK}|[\s,.:;\-]", "", about))) or of_doc and not re.sub(rf"{_ANY}|{JUNK}|[\s,.:;\-]", "", about):
                total = n
                continue
            about = re.sub(rf"^(?:{_ANY})", "", about)
            level, word = self.flavor(seg)
            try:
                got = self.topics(about if about else seg, name, n=n)
            except Unknown as e:
                if len(cuts) == 1:
                    raise
                self.missing.append((f"{n} on {e}" if n else f"the rest on {e}", str(e)))
                continue
            for g in got:
                out.append({**g, "level": g["level"] or level, "word": g["word"] or word})
        return out, total

    # ------------------------------------------------------------------ the clause rule
    def rule(self, c: str, low: str, q: bool) -> bool:
        """Takes a clause about a document. True when it did."""
        if self.p.ctx.attachments and re.search(rf"{_ANY}|{QN}", low):
            return False  # it's about the file they attached, which only Claude can read here
        q = bool(q and re.match(r"^(?:what|which|when|how|who|where|why|is|are|do|does|did|have|has|had|should)\b", low))
        low = re.sub(r"^(?:let'?s|let us|i want (?:you )?to|i(?:'d| would) like (?:you )?to|i need (?:you )?to|you should|please)\s+(?=(?:make|create|generate|build|add|include|do|have)\b)", "", low)
        low = re.sub(r"^(?:(?:just|also|only|actually|then|now|instead|so|and|ok(?:ay)?|(?:can|could|would) (?:you|u))\s+)+(?=(?:make|create|add|include|do|give|remove|put|replace|change)\b)", "", low)
        self.missing: list[tuple[str, str]] = []
        took = self._read(c, low, q)
        if took:
            for text, why in self.missing:
                self.p._claude(text, f"nothing on the map matches “{why}”")
        return took

    def _read(self, c, low, q):
        m = re.match(r"^(?:we(?:'re| are|'ll be)|i(?:'m| am|'ll be))\s+(?:now |just |currently )?(?:covering|doing|working on|learning|going over|teaching|on)\s+(.+)$", low)
        if m and not q:
            try:
                parts = self.topics(re.split(r",\s*(?:specifically|especially|mainly|particularly)\s+", m.group(1))[-1], self._name())
            except (Unknown, Ask):
                return False
            if self.cur and self.cur["do"] == "make" and not self.cur["parts"]:
                self.cur["parts"] = parts
            else:
                self.now = parts
                self.p._do(op="say", text="")
            return True
        for f in (self._equations, self._edit_numbers, self._resize, self._add, self._make, self._refine):
            if f(c, low, q):
                return True
        return False

    def _name(self) -> str:
        return self.p._need_student()[0]

    def _start(self, doc: str, do: str, **kw) -> dict:
        a = {"op": "paper", "student": self._name(), "subject": self.p.subject, "doc": doc, "do": do, "parts": [], "total": 0, "nums": [], **kw}
        self.p.actions.append(a)
        self.cur = a
        return a

    def _equations(self, c, low, q):
        if not re.search(EQS, low):
            return False
        doc = self.target(low) or "Guided"
        if doc != "Guided" and re.search(r"\b(?:just|only)\b", low):
            return False  # nothing but an equation sheet: not a quiz
        rest = re.sub(rf"{EQS}|{_ANY}|\b(?:page|contain|as|an?|start(?:ing)?|off|entire|needed|physics|calculus|separated by|subject|topic|before|ones)\b|{JUNK}|[\s,./()\-]", "", re.sub(CREATE, "", low))
        if len(rest) > 24:
            return False
        if self.cur and self.cur["do"] == "make" and self.cur["doc"] == doc:
            self.cur["first"] = "equations"
        elif re.search(CREATE, low) and doc == "Guided" and not re.search(r"^(?:start|put|add|include)", low):
            self._start(doc, "make", first="equations")
        else:
            self._start(doc, "equations")
        return True

    def _edit_numbers(self, c, low, q):
        nums = self.numbers(low)
        last = re.search(rf"\b(?:the )?(last|first)\s+({_NUMW})?\s*{QN}", low)
        if last and not nums and re.match(r"^(?:remove|delete|drop|take|cut|replace|swap|change|rewrite)", low):
            k = _WORDNUM.get(last.group(2)) or int(last.group(2)) if last.group(2) else 1
            nums = [-(i + 1) for i in range(k)] if last.group(1) == "last" else list(range(1, k + 1))
        doc = self.target(low, counted=True) or "Eval"
        m = re.match(r"^(?:remove|delete|drop|take (?:out|off|away)|cut|get rid of|skip|exclude)\b", low)
        if m and nums:
            self._start(doc, "remove", nums=nums)
            self.nums = nums
            return True
        m = re.match(rf"^(?:no|remove|delete|drop|exclude|avoid|take out|get rid of)\s+(?:any |the |all |all the )*(?:{QN})?\s*(?:about|on|with|for|of|involving)?\s*(.+?)(?:\s+(?:on|from|in) (?:the )?(?:{_ANY})|\s+yet)?$", low)
        if m and (re.search(QN, low) or self.cur or self.docs(low)) and not re.search(rf"^(?:{_ANY})|homework (?:for|today)", m.group(1)):
            parts = self.topics(m.group(1), self._name())
            if self.cur and self.cur["do"] == "make":
                self.cur["avoid"] = [*self.cur.get("avoid", []), *parts]
            else:
                self._start(doc, "remove", avoid=parts)
            return True
        rep = re.match(r"^(?:replace|swap(?: out)?|change|switch(?: out)?)\s+(.+?)\s+(?:with|for|to|into)\s+(.+)$", low)
        it = re.match(r"^(?:replace|swap|change|switch)\s+(?:it|them|those|these|that one)\s+(?:with|for|to)\s+(.+)$", low)
        if it and self.nums or rep and nums and not self.numbers(rep.group(2)):
            what = it.group(1) if it and self.nums else rep.group(2)
            nums = self.nums if it and self.nums else nums
            if self.cur and self.cur["do"] == "remove" and self.cur["nums"] == nums:
                self.p.actions.remove(self.cur)
            level, word = self.flavor(what)
            parts, total = self.parts(what, self._name())
            if not parts and re.sub(rf"{JUNK}|{HARD}|{EASY}|[\s,.\-]", "", re.sub(r"\blike the rest\b.*", "", what)):
                parts = self.topics(re.sub(r"\blike the rest\b.*", "", what), self._name())
            self._start(doc, "swap", nums=nums, parts=parts, level=level, word=word, total=total or sum(p["n"] for p in parts))
            return True
        a = re.match(rf"^(?:make|have|do|turn|change)\s+(?:an? )?(?:{QN}|number|#)?\s*(\d+)\s+(?:just |exactly |more )?(?:like|similar to|the same as)\s+(?:{QN}|number|#)?\s*(\d+)\b", low)
        if a:
            self._start(doc, "swap", nums=[int(a.group(1))], like=int(a.group(2)))
            return True
        a = re.search(rf"\b(?:like|similar to|same as|just like)\s+(?:{QN}|number|#)\s*(\d+)", low)
        if a and re.match(r"^(?:add|give|make|create|include|put|another|\d+|one|two|three)\b", low):
            n = self.count(re.sub(rf"(?:like|similar to|same as|just like)\s+(?:{QN}|number|#)\s*\d+.*", "", low)) or next(
                (_WORDNUM.get(w) or int(w) for w in re.findall(rf"\b({_NUMW})\b", low[: a.start()])), 1)
            self._start(doc, "add", like=int(a.group(1)), total=n)
            return True
        nums = nums or [int(x) for x in re.findall(r"^(?:change|make|swap|redo|replace|refresh)\s+(?:the )?(?:numbers? )?(?:on|in|of|for)?\s*#?(\d{1,2})\b(?!\s*(?:questions?|problems?|more))", low)]
        if nums and re.match(r"^(?:change|make|swap|redo|replace|refresh|rewrite|new numbers|different numbers)\b", low):
            level = 3 if re.search(HARD, low) else 1 if re.search(EASY, low) else 0
            left = re.sub(rf"{EASY}|{HARD}|{QN}|{JUNK}|{_ANY}|^(?:change|make|swap|redo|replace|refresh|rewrite)|\d+|numbers?|different|inverse|onto|one|[\s,.()&\-–]", "", low)
            if len(left) <= 4:
                self._start(doc, "swap", nums=nums, level=level)
                return True
        return False

    def _resize(self, c, low, q):
        doc = self.target(low, counted=True)
        ref = re.search(rf"\b(?:it|this|that|them)\b|{_ANY}", low)
        if re.match(r"^make (?:an?|another|new) ", low) and self.docs(low):
            return False
        if re.match(r"^(?:make|shorten|cut|trim|compress|reduce|lengthen|extend|expand|keep)\b", low) and (ref or re.match(r"^(?:shorten|reduce|lengthen|extend|trim)", low)) and (doc or self.cur):
            doc = doc or self.cur["doc"]
            low = re.sub(r"\binstead of (?:the )?\d+\b", " ", low)
            left = re.sub(rf"{_ANY}|\b(?:make|shorten|cut|trim|reduce|lengthen|extend|expand|keep|shorter|longer|smaller|bigger|down|by|half|so|add|one|questions?|problems?|{_NUMW})\b|{JUNK}|[\s,.()\-–]", "", low)
            n = self.count(low)
            if n and len(left) <= 6:
                if self.cur and self.cur["do"] == "make":
                    self.cur["total"] = n
                    return True
                self._start(doc, "count", total=n, **({"scope": "start"} if re.search(r"\bat the (?:beginning|start)\b", low) else {}))
                return True
            way = re.search(r"\b(short(?:er|en)?|cut|trim|reduce|smaller|half)\b|\b(long(?:er)?|lengthen|extend|expand|bigger)\b", low)
            if way and len(left) <= 4:
                if self.cur and self.cur["do"] == "make":
                    self.cur["scale"] = .75 if way.group(1) else 1.3
                else:
                    self._start(doc, "shorter" if way.group(1) else "longer")
                return True
            if self.cur and self.cur["do"] == "make" and re.search(HARD + "|" + EASY, low) and len(re.sub(rf"{HARD}|{EASY}", "", left)) <= 6:
                self.cur["level"] = self.flavor(low)[0]
                return True
            if doc and self.flavor(low)[0] and len(re.sub(rf"{HARD}|{EASY}", "", left)) <= 6:
                self._start(doc, "level", level=self.flavor(low)[0])
                return True
        return False

    def _add(self, c, low, q):
        m = re.match(rf"^(?:add|include|put|throw in|insert|give (?:me|him|her|them)|create|make|have|do)?\s*(?:in )?(.*)$", low)
        adding = re.match(r"^(?:add|include|put|throw in|insert)\b", low)
        more = re.match(rf"^(?:give (?:me|him|her|them)|create|make|do|have|cover)?\s*(?:me )?(?:an?other |some |a few |a couple |{_NUMW})?\s*(?:more|extra|additional|another(?! (?:\w+ )?(?:homework|hw|eval|quiz|guided|worksheet)))\b", low) or re.match(rf"^(?:{_NUMW}) more\b", low)
        some = re.match(rf"^(?:give (?:me|him|her|them)|create|make)\s+(?:(?:a few |some |a couple (?:of )?|(?:{_NUMW})\s+)(?:[\w\-]+ ){{0,3}}|sat |practice |more ){QN}|^(?:give (?:me|him|her|them)|create) {QN}\b", low) and not re.search(_ANY.replace(r"work\s?sheets?", r"xx"), low.split(" on ")[0])
        cover = re.match(r"^cover\s+(.+?)\s+on (?:the )?(?:guided|worksheet)", low)
        if not (adding or more or some or cover) or q:
            return False
        if re.search(r"\b(?:number lines?|visuals?|diagrams?|graphs?|plots?|proofs?|solutions?|answers?|definitions?|pictures?|images?|weakness|strength|session)\b", low) and not re.search(rf"\b{QN}\b", low):
            return False
        doc = self.target(low) or ("Homework" if re.search(r"\bpractice\b", low) else "Eval" if re.search(QN, low) else None)
        if not doc:
            return False
        name = self._name()
        body = re.sub(rf"\b(?:to|on|in|for|at|from)?\s*(?:the |his |her |their |an? |this )*(?:end of |start of |beginning of )?(?:the )?(?:{_ANY})(?: at the (?:end|start|beginning))?", " ", cover.group(1) if cover else m.group(1))
        body = re.sub(r"\bat the (?:very )?(?:end|start|beginning|bottom|top)\b|\btoo\b|\bin$", " ", body)
        if re.fullmatch(r"\s*(?:it|this|that|them|these|those)\s*", body):
            return False  # "add it": what?
        avoid = self._avoid(body, name)
        body = re.sub(AVOID, " ", body)
        parts, total = self.parts(body, name)
        if not parts:
            n = total or self.count(low) or (1 if re.search(r"\b(?:one|a|another)\b (?:more )?(?:question|problem)", low) else 0)
            parts = [{**p, "n": 0} for p in self.topics(body, name)] if re.sub(rf"{JUNK}|{HARD}|{EASY}|{_NUMW}|[\s,.\-]", "", body) or not n else []
            total = n
        if self.cur and avoid:
            self.cur["avoid"] = [*self.cur.get("avoid", []), *avoid]
        if self.cur and self.cur["do"] == "count" and not parts:
            return True  # "make it 10 questions so add one more" says it twice
        if self.cur and self.cur["do"] == "make" and self.cur["doc"] == doc and not more:
            self._today_too()
            self.cur["parts"] += parts
            if total and not self.cur["total"]:
                self.cur["total"] = total
            return True
        if self.cur and self.cur["do"] == "make" and self.cur["doc"] == doc:  # "Create a homework of 8 on radicals. Add 12 more on…"
            self.cur["total"] = (self.cur["total"] or sum(p["n"] for p in self.cur["parts"])) + (sum(p["n"] for p in parts) or total or 0)
            self.cur["parts"] += parts or [{"topics": [], "drill": "", "n": total or 0, "level": self.flavor(low)[0], "word": self.flavor(low)[1], "label": "", "same": True}]
            return True
        self._start(doc, "add", parts=parts, total=total or sum(p["n"] for p in parts), level=self.flavor(low)[0], word=self.flavor(low)[1])
        return True

    def _make(self, c, low, q):
        docs = self.docs(low)
        if re.match(rf"^give (?:the |his |her |this |that |their )?(?:{_ANY})\b", low):
            return False  # "give the quiz some more…" adds to it: making a new one would replace it
        if not docs or q or not re.match(CREATE, low):
            return False
        if re.match(r"^(?:give|get|send|have|do|need|want|update)\b", low) and not re.match(rf"^\w+ (?:me |us |him |her |them |\{{name\}} )?(?:an? |another |the |some |new |more |short |quick |\d+[- ]question )*(?:{_ANY})(?!'s)", low):
            return False  # "give me an empty graph for 2b on the worksheet" isn't asking for a worksheet
        name = self._name()
        head = re.split(rf"(?:{_ANY})", low, maxsplit=1)
        if re.search(r"\b(?:on|in|of|from|for|to|at) (?:the|this|that|her|his|their|\{name\}(?:'s)?|today'?s?) (?:new |current |last )*$", head[0]) and not re.search(rf"{QN}|{EXAMPLES}|{EQS}", head[0]) \
                and re.sub(rf"^\w+|\{{name\}}(?:'s)?|{JUNK}|{EASY}|{HARD}|\b(?:{_NUMW})\b|[\W\d]", "", head[0]):
            return False  # "make the equations stick out on the worksheet" is about what's on it
        tail = re.sub(r"\s*\b(?:for|with) \{name\}(?!')", "", low[len(head[0]):])
        tail = re.sub(rf"^(?:(?:{_ANY})[\s,]*(?:and |& |for |, )?(?:an? |the )?(?:new )?)+", "", tail)
        tail = re.sub(r"^(?:for \{name\}|to be|be|so that it|so it|that|which|in the following format:?|as follows:?)\s*", "", tail).strip(" ,:")
        op = dict(level=self.flavor(low)[0], word=self.flavor(low)[1])
        if re.search(EXAMPLES, low):
            op["examples"] = True
            tail = re.sub(rf"\b(?:with |and |include )?(?:clear )?(?:{EXAMPLES})(?: (?:on|for))?", " ", tail)
        op["avoid"] = self._avoid(tail, name)
        tail = re.sub(AVOID, " ", tail)
        self.listing = bool(re.search(r"\b(?:the )?following\b", tail))
        tail = re.sub(r"\b(?:with |in |on |covering )*(?:the )?following(?: (?:topics?|format|sections?))?\s*:?", " ", tail)
        tail = re.sub(rf"\b(?:the )?(?:topics?|content|material|concepts?)\s+(?:that (?:were|are) |tested |covered |used |seen )*(?:in|on|from)\s+(?=(?:the |his |her |last week'?s |our )*(?:{_ANY}))", " like ", tail)
        lk = re.search(rf"\b(?:like|similar to|same as|based on|just like|matching|modeled (?:on|after)|to be like)\s+(?:the |a |his |her |their |those (?:in|on|from) (?:the )?|questions (?:in|on|from) (?:the )?|all |any )*"
                       rf"((?:last|past|previous|today'?s?|this) (?:week|session|time)?(?:'?s)?\s*)?({_ANY})(?: (?:from |on )(.{{0,12}}))?", tail) or (
             re.search(r"\b(?:like|similar to)\s+((?:last|past|previous) (?:week|session|time)(?:'?s)?)()()", tail))
        if lk:
            op["like"] = (self.docs(lk.group(2)) or [docs[0]])[0]
            when = (lk.group(1) or "") + (lk.group(3) or "")
            op["when"] = "last" if re.search(r"last|past|previous", when) else ""
            tail = (tail[: lk.start()] + " " + tail[lk.end():]).strip(" ,.")
            if re.search(r"\b(?:and|or|plus) (?:in |the |from )*(?:past|previous|prior|last week'?s?) (?:homeworks?|topics?|questions?|sessions?)\b.*", tail):
                tail = re.sub(r"\b(?:and|or|plus) (?:in |the |from )*(?:past|previous|prior|last week'?s?) (?:homeworks?|topics?|questions?|sessions?)\b.*", " and past topics", tail)
            tail = re.sub(r"\b(?:just |but |slightly |a (?:little|bit) )*(longer|shorter)\b", lambda m: (op.__setitem__("scale", 1.3 if m.group(1) == "longer" else .75), " ")[1], tail)
            tail = re.sub(r"\b(?:questions?|problems?|topics?|same length|length|difficulty|diffuculty|similar|same|and|in|with|week's|evaluation|just|but|a|little|bit|slightly|for|\{name\}|to|be)\b|[\s,.;()]", " ", tail)
        before = re.sub(CREATE, "", head[0])
        parts, total = self.parts(tail, name) if re.search(r"\d|\b(?:two|three|four|five|six|seven|eight|nine|ten)\b", tail) else ([], None)
        total = total or self.count(before + " questions" if re.search(r"\d+[- ]?$", before.strip()) else before) or None
        if not parts and re.sub(rf"{JUNK}|{HARD}|{EASY}|[\s,.:;\-()]", "", re.sub(WORDP, "", tail)):
            body = re.sub(rf"\b(?:about |around |of )?(?:{_NUMW})\s*(?:-\s*\d+\s*)?{QN}\b(?: long)?", " ", tail)
            if re.sub(rf"{JUNK}|[\s,.]", "", body):
                parts = self.topics(body, name)
        if not parts and not lk and re.search(rf"\b(?:{SESSION})\s*$", tail) and re.search(r"\b(?:these|this|those|today\w*|same|current|covered)\b", tail):
            parts = self.topics("these topics", name)
        for d in docs if len(docs) > 1 and re.search(rf"(?:{_ANY})\s*(?:,|and|&|\+)\s*(?:an? |the )?(?:new )?(?:{_ANY})", low) else docs[:1]:
            fresh = bool(re.match(r"^(?:remake|redo|re-do|regenerate|refresh|replace|change|rewrite|update)\b", low)) or bool(re.search(r"\b(?:different|new|another)\b", before))
            self._start(d, "make", parts=[dict(p) for p in parts] if d != "Guided" or not total else parts, total=total or 0, fresh=fresh, **op)
        self.both = [a for a in self.p.actions[-len(docs):] if a.get("op") == "paper"]
        return True

    def _avoid(self, text: str, name: str) -> list[dict]:
        out: list[dict] = []
        for m in re.finditer(AVOID, text):
            try:
                out += self.topics(m.group(1), name)
            except (Unknown, Ask):
                self.missing.append((f"leave out {m.group(1)}", m.group(1)))
        return out

    def _today_too(self, a: dict | None = None) -> None:
        """'Also include some past topics' adds to today's topics; it doesn't replace them."""
        a = a or self.cur
        if a and a["do"] == "make" and not a["parts"] and not a.get("like") and a["doc"] != "Guided":
            a["parts"] = self.topics("these topics", self._name())

    def _refine(self, c, low, q):
        """More about the paper just asked for: '5 questions on inverses', 'Focus on the first two sections'."""
        cur = self.cur
        if not cur or cur["do"] not in ("make", "add") or q:
            return False
        if re.match(r"^(?:check|mark|update progress|undo|next session|for (?:the )?next session|save|plan)\b", low):
            return False
        if re.search(EXAMPLES, low) and len(low) < 160:
            cur["examples"] = True
            low = re.sub(EXAMPLES, " ", low)
            if len(re.sub(rf"{JUNK}|[\s,.]", "", low)) < 30:
                return True
        m = re.match(r"^(?:just |but |only )?(?:a (?:little|bit) |a little bit |slightly |much |just )*(longer|shorter)$", low)
        if m and cur["do"] == "make":
            cur["scale"] = 1.3 if m.group(1) == "longer" else .75
            return True
        if re.match(r"^(?:(?:keep|with|of|in) )?(?:the |a )*(?:similar|same) (?:in |question )*(?:length|size|difficulty|diffuculty|format|style|quantity|amount)\b", low) and len(low) < 90:
            return True  # that's how it comes anyway
        name = self._name()
        if self.listing and len(low) < 90 and not re.match(CREATE, low):
            try:
                cur["parts"] += self.topics(low, name)
                return True
            except Unknown:
                pass
        extra = bool(re.match(r"^(?:also |and |plus |then )*(?:also|include|add|some|a few)\b", low))
        body = re.sub(r"^(?:and |then |also |let's |lets |please |i want |it should |they should |start(?:ing)? (?:it |the \w+ )?(?:off )?with |begin with |include |have |from there,? |make |do |the rest (?:should be |on )|end with |finish with |primarily |mostly )+", "", low)
        n = self.count(low)
        if n and not re.sub(rf"{_ANY}|{QN}|{JUNK}|\b(?:{_NUMW})\b|\b(?:keep|similar|same|longer|shorter|as|last week|week'?s?|size|amount|do|her|him)\b|[\s,.()\-–]", "", body):
            cur["total"] = n
            return True
        try:
            parts, total = self.parts(body, name)
            if not parts and re.match(r"^(?:focus|only|just|cover|include|primarily|mostly|make it|test|use|do|on|about|questions? (?:on|about)|make sure|and |also |let's|lets|it should|the rest|all)\b", low):
                parts = self.topics(re.sub(r"^(?:focus(?: it| these| this)? (?:on|around)|only (?:on )?|just (?:on )?|cover(?:ing)?|test(?:ing)?|use|primarily|mostly)\s*", "", body), name)
        except Unknown:
            return False
        if not parts:
            return False
        only = bool(re.match(r"^(?:only|just|focus)", low))
        for a in getattr(self, "both", None) or [cur]:
            if only and all(not p["n"] for p in a["parts"]):
                a["parts"] = [dict(p) for p in parts]
            else:
                if extra:
                    self._today_too(a)
                a["parts"] += [dict(p) for p in parts]
            if total:
                a["total"] = total
        return True


def summary(parts: list[dict], cat) -> str:
    """What a paper covers, in a few words: '5 on inverse functions, 15 on past topics'."""
    bits = []
    for p in parts:
        name = p.get("label") or ""
        if p.get("topics") and (not name or len(p["topics"]) == 1):
            name = papers.title_of(cat, p["topics"][0])
        bits.append((f"{p['n']} on " if p.get("n") else "") + (name or "the session's topics"))
    return ", ".join(dict.fromkeys(bits))


__all__ = ["Reader", "summary", "number"]
