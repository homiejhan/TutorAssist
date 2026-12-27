"""A typed message → actions, by rules.

The rules are strict on purpose. Changing a student's record on a wrong guess is worse than
not acting, so a clause must be read in full: words that fit no rule and no topic make it
``{"op": "claude"}`` ("this part needs Claude"), and words that fit several topics raise
``Ask``. Nothing is written until the whole message has been read.
"""
from __future__ import annotations

import datetime as dt
import re

from .. import maps, roster
from . import grading
from .request import Reader
from .topics import _NUM, _ORD, Ask, Finder, Sheet, Unclear, Unknown, number

DOC = (r"\b(home\s?works?|hw|evals?|evaluations?|quiz(?:zes)?|work\s?sheets?|questions?|practice|problems?|sheets?|pages?|plots?|"
       r"visuals?|graphics?|diagrams?|solutions?|answers?|answer key|examples?|guided?|guide|module|test|exam|pdfs?|documents?|"
       r"number lines?|equations?|feedback form)\b")
# The documents themselves ("absolute value equations" and "graphs" are topics, too).
PAPER = r"\b(home\s?works?|hw|evals?|evaluations?|quiz(?:zes)?|work\s?sheets?|questions?|practice|problems?|sheets?|pages?|answers?|answer key|module|test|exam|pdfs?|documents?)\b"
MAKE = (r"\b(create|make|generate|write|build|redo|remake|refresh|replace|change|swap|fix|add|include|remove|reduce|shorten|"
        r"lengthen|compress|expand|grade|solve|explain|give|draw|ensure|use|turn|convert|format|put|focus|rework|check his|check her)\b")
VERBS = (r"check|tick|mark|uncheck|untick|unmark|update|create|make|generate|give|build|write|cover|queue|plan|add|put|save|keep|"
         r"remove|drop|skip|clear|start|show|open|print|what|what's|whats|which|how|when|set|change|turn|pause|resume|cancel|"
         r"schedule|let's|lets|next session|next time|we|he|she|they|i|i'm|don't|do not|note|go|begin|redo|replace|undo|just|only|"
         r"redraw|draw|fix|compress|reduce|shorten|swap|refresh|regenerate|rewrite|highlight|visualize|format|"
         r"didn't|did not|teach|review|leave|move on|tell|find|prep|include|continue")
POINT = {"these", "those", "them", "this", "it", "that", "everything", "all", "worksheet", "original", "todays", "today's", "both"}
POINT_FILL = POINT | {"of", "the", "topics", "topic", "concepts", "concept", "problems", "ones", "stuff", "material", "content",
                      "sections", "section", "were", "there", "on", "guided", "sheet", "from", "today", "session", "in", "class",
                      "whole", "thing", "things", "here", "above", "we", "did", "covered", "that's", "are", "is", "last", "his",
                      "her", "their", "our", "map", "same", "to", "test", "with", "him", "queue", "queued", "list"}
SUBJ = r"(?:we|i|he|she|they|you|the student|my student|\{name\})"
AUX = r"(?:'ve|'s|'d|\s+(?:have|has|had|just|already|also|only|finally|really|actually|all|now|both|pretty much|basically))*"
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
NEXT = r"(?:the\s+)?next\s+(?:session|time|class|lesson|meeting|week)"
FILL_NEXT = re.compile(
    r"^(?:whatever|what|whats|what's|what is|what comes|the topics that come|topics that come|move on to|go (?:on )?to|go into)?\s*"
    r"(?:whatever's |what's |what is |what comes |whats |the )?(?:next|new|upcoming)\s*"
    r"(?P<n>\d+|two|three|four|five|couple)?\s*(?:of\s+)?(?:topics?|subsections?|sections?|concepts?|ones?|content|material|things?)?"
    r"(?:\s*(?:sequentially|in (?:the )?(?:sequence|order|line|list|map)|on (?:his|her|their|the) map|on the list|up))?$")


# --------------------------------------------------------------------------- text helpers
# A clause that starts like this asks something ("what I told you…" doesn't).
QUESTION = re.compile(r"^(?:what(?:'s|s)?(?: (?:is|are|was|were|did|do|does|should|have|has|had|comes?|topics?|lessons?|can|else|about|sessions?|time)\b|$|(?<=s) )"
                      r"|which |when(?:'s| is| do| does| are| did) |how(?:'s)? (?:far|much|many|is|are|about|did|does)?|who(?:'s| is| do| am| are) |where(?:'s| is| are) "
                      r"|(?:have|has|had|did|do|does|is|are|was|were|should|can) (?:we|he|she|they|i|it|there|\{name\}|the|his|her|their|any|all|these|those|this|that)\b)", re.I)
# Lead-ins that belong to what follows: "For progress, check off…", "Today, let's…".
LEAD = re.compile(rf"^(?:(?:and |also |so |ok |for )?(?:the )?(?:feedback|progress)|today|tomorrow|then|now|also|actually|ok(?:ay)?|for now|first|second|lastly|finally|"
                  rf"(?:for |in |during )?{NEXT}|on (?:the |his |her |their )?(?:guided(?: worksheet)?|worksheet|eval(?:uation)?|quiz|homework)|\w+ (?:days?|weeks?) ago|last (?:session|time|week|class)|for (?:today|\{{name\}}|[A-Z]\w+))$", re.I)


def tidy(text: str) -> str:
    t = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\u00a0", " ")
    t = re.sub(r"\s*\n\s*", "\n", t.strip())
    t = re.sub(r"\b(?:ne{2,}xt|nxt|nect|enxt)\b", "next", t, flags=re.I)
    t = re.sub(r"\(([^()]*)\)", r", \1,", t)  # an aside is one more clause
    return re.sub(r"[ \t]+", " ", t)


# "If she finishes these, check them off": nothing in that sentence has happened yet.
MAYBE = re.compile(r"^(?:(?:and|but|so|then|also|ok(?:ay)?|for \w+)[, ]+)*(?:if|unless|once|when(?=\s+(?:we|he|she|they|i|you|the|\w+ (?:finish|get|is|has|does))\b)|whenever|assuming|in case|"
                   r"as soon as|after (?:we|he|she|they|i)|until|supposing)\b(?!.*\x01$)", re.I)


def clauses(text: str, names: list[str] | tuple = ()) -> list[str]:
    """The message in pieces, each with one thing in it. `names`: a student's name can start one, too."""
    out: list[str] = []
    who = "|".join(re.escape(n) for n in names)
    starts = VERBS + (rf"|(?:{who})(?='s\b|\s+(?:also|just|already|only|has|had|is|did|didn't|hasn't|needs?|still|struggl\w+|cover\w*|finish\w*|knows?|understand\w*))" if who else "")
    for s in re.split(r"(?:[!?;\n]+|\.(?=\s|$))\s*", re.sub(r"\?", "?\x00", tidy(text)).replace("?\x00", " \x01?")):
        s = s.strip(" ,")
        if not s:
            continue
        if MAYBE.match(s):
            out.append(s.rstrip("\x01 ").strip())
            continue
        q = s.endswith("\x01")
        s = s.rstrip("\x01 ").strip()
        parts = re.split(rf"\s*,?\s+(?:and then|and also|and|then|but|so|also|plus)\s+(?=(?:{starts})\b)|\s*,\s*(?=(?:{starts})\b)|"
                         rf"\s*,\s*(?:and|then|so|but)\s+(?=(?:{starts})\b)", s, flags=re.I)
        parts = [p.strip(" ,") for p in parts if p and p.strip(" ,")]
        i = 0
        while i < len(parts) - 1:
            if LEAD.match(parts[i]):
                parts[i: i + 2] = [f"{parts[i]}, {parts[i + 1]}"]
            else:
                i += 1
        out += [p + ("?" if q and i == len(parts) - 1 else "") for i, p in enumerate(parts)]
    return out


def _strip_polite(c: str) -> str:
    prev = None
    while prev != c:
        prev = c
        c = re.sub(r"^(?:ok(?:ay)?|hey|hi|hello|please|pls|thanks|thank you|also|actually|now|and|then|so|but|oh|yes|yeah|alright|"
                   r"feedback|for (?:the )?feedback|for progress|just to note|well|today|great|perfect|cool|for now)\b[\s,:\-]*(?=\S)", "", c, flags=re.I)
        c = re.sub(r"^(?:can|could|would|will) (?:you|we|u)(?: please| also| just)*\s+", "", c, flags=re.I)
        c = re.sub(r"^(?:i(?:'d| would) like (?:you )?to|i want (?:you )?to|i need (?:you )?to|go ahead and|let's go ahead and|"
                   r"make sure (?:to|you)|remember to|be sure to|you can)\s+", "", c, flags=re.I)
        c = re.sub(r"[\s,]+(?:please|pls|thanks|thank you|accordingly|for me|real quick|if you can|as well|too|then|now|feedback)$", "", c, flags=re.I)
    return c.strip(" ,")


def _no_reason(c: str) -> str:
    """'check these off as we've covered them before' → 'check these off'."""
    return re.sub(r"[\s,]+(?:as|since|because|cause|given that|assuming)\s+(?:we|he|she|they|i|you|it|that|those|these|\{name\})\b.*$", "", c, flags=re.I)


# --------------------------------------------------------------------------- dates and times
def find_date(text: str, today: dt.date, *, past: bool = False) -> tuple[dt.date | None, str]:
    """A day named in the text, and the text without it."""
    t = text
    def cut(m):  # noqa: E306
        return (t[: m.start()] + " " + t[m.end():]).strip()
    m = re.search(r"\b(?:on |for |from )?(today|tonight|this (?:morning|afternoon|evening)|tomorrow|yesterday)(?:'s)?\b", t, re.I)
    if m:
        w = m.group(1).lower()
        d = today + dt.timedelta(days=1 if w == "tomorrow" else -1 if w == "yesterday" else 0)
        return d, cut(m)
    m = re.search(r"\b(\w+) (day|week)s? ago\b", t, re.I)
    if m and (number(m.group(1)) or m.group(1).lower() == "a"):
        n = number(m.group(1)) or 1
        return today - dt.timedelta(days=n * (7 if m.group(2).lower() == "week" else 1)), cut(m)
    m = re.search(rf"\b(?:on |for |from )?(next |last |this |coming )?({'|'.join(d[:3] + '(?:' + d[3:] + ')?' for d in WEEKDAYS)}|tues|thurs|thur|weds)(?:'s)?\b", t, re.I)
    if m and (m.group(2).lower() != "sat" or m.group(1) or m.group(0).lower().startswith("on ")):  # "SAT math" isn't a Saturday
        wd = next(i for i, d in enumerate(WEEKDAYS) if d.startswith(m.group(2).lower()[:3]))
        rel = (m.group(1) or "").strip().lower()
        if rel == "last" or (past and rel != "next"):
            back = (today.weekday() - wd) % 7
            return today - dt.timedelta(days=back or (7 if rel == "last" else 0)), cut(m)
        ahead = (wd - today.weekday()) % 7
        if rel == "next" and ahead == 0:
            ahead = 7
        return today + dt.timedelta(days=ahead), cut(m)
    m = re.search(r"\b(?:on |for |from )?(\d{4})-(\d{2})-(\d{2})\b", t)
    if m:
        try:
            return dt.date(*map(int, m.groups())), cut(m)
        except ValueError:
            return None, text
    m = re.search(r"\b(?:on |for |from )?(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", t) or None
    mm = re.search(rf"\b(?:on |for |from )?({'|'.join(MONTHS)})[a-z]*\.? (\d{{1,2}})(?:st|nd|rd|th)?\b", t, re.I)
    hit = m or mm
    if hit:
        mon = int(m.group(1)) if m else MONTHS.index(mm.group(1).lower()[:3]) + 1
        day, yr = int(hit.group(2)), today.year
        if m and m.group(3):
            yr = int(m.group(3)) + (2000 if len(m.group(3)) == 2 else 0)
        try:
            d = dt.date(yr, mon, day)
        except ValueError:
            return None, text
        if not (m and m.group(3)):  # no year given: the nearest one that makes sense
            if past and d > today:
                d = d.replace(year=yr - 1)
            elif not past and (today - d).days > 60:
                d = d.replace(year=yr + 1)
        return d, cut(hit)
    return None, text


_T = r"(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?|a|p)?"


def _clock(h: str, m: str | None, ap: str | None, near: int | None = None) -> int | None:
    """Minutes after midnight. Without am/pm, 1–8 means the afternoon (tutoring hours) and 9–12 the day."""
    hh, mm = int(h), int(m or 0)
    if hh > 23 or mm > 59:
        return None
    if ap:
        hh = hh % 12 + (12 if ap.lower().startswith("p") else 0)
    elif hh < 13:
        hh = hh % 12 + 12 if hh == 12 or hh <= 8 else hh
        if near is not None and hh * 60 + mm <= near and hh < 12:
            hh += 12
    return hh * 60 + mm


def find_times(text: str) -> tuple[int, int, bool, str] | None:
    """(start, end, whether the length was assumed, the text without the times)."""
    m = re.search(rf"\b(?:from |at )?{_T}\s*(?:-|–|to|until|till)\s*{_T}(?![\w/])", text, re.I)
    if m:
        a, am, ap1, b, bm, ap2 = m.groups()
        end = _clock(b, bm, ap2)
        start = _clock(a, am, ap1 or (ap2 if ap2 and int(a) % 12 <= int(b) % 12 else None))
        if start is not None and end is not None:
            if end <= start:
                end = _clock(b, bm, None, start) if not ap2 else end
            if end is not None and end > start:
                return start, end, False, (text[: m.start()] + " " + text[m.end():]).strip()
        return None
    m = re.search(rf"\b(?:at|@)\s*{_T}(?![\w/])", text, re.I) or re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)(?!\w)", text, re.I) \
        or re.search(r"\b(\d{1,2}):(\d{2})()(?!\w)", text)
    if not m:
        return None
    start = _clock(m.group(1), m.group(2), m.group(3) or None)
    rest = (text[: m.start()] + " " + text[m.end():]).strip()
    if start is None:
        return None
    d = re.search(r"\bfor\s+(?:(an?|\d+(?:\.\d+)?|one|two|three)\s*(?:and a half\s*)?(hours?|hrs?|h|minutes?|mins?|min)|(half an hour))\b( and a half)?", rest, re.I)
    mins, assumed = 60, True
    if d:
        if d.group(3):
            mins = 30
        else:
            w = d.group(1).lower()
            n = 1.0 if w in ("a", "an") else float(_NUM.get(w, 0) or w)
            half = "half" in d.group(0)
            mins = int(n * (60 if d.group(2).lower().startswith("h") else 1)) + (30 if half and d.group(2).lower().startswith("h") else 0)
        assumed = False
        rest = (rest[: d.start()] + " " + rest[d.end():]).strip()
    return start, start + mins, assumed, rest


# --------------------------------------------------------------------------- the parser
MAKE_FIRST = r"^(?:make|create|generate|write|add|remove|replace|swap|change|redo|give|build|update|include|put|fix)\b"


class Parser:
    def __init__(self, ctx, data: dict, cat):
        self.ctx, self.data, self.cat = ctx, data, cat
        self.students = [s for s in data.get("students", []) if str(s.get("name", "")).strip()]
        self.who: list[str] = [ctx.student] if ctx.student else []  # who the message is about so far
        self.subject: str | None = None
        self.last: dict[str, list[str]] = {}  # student → the topics the previous clause named
        self.day: str | None = None          # a session date the clause names ("last Tuesday")
        self.done: dict[str, list[str]] = {}  # student → topics this message marks covered
        self.finders: dict[tuple, Finder] = {}
        self.actions: list[dict] = []
        self.unmatched: list[tuple[str, str]] = []  # worksheet problems that match no topic
        self.reader = Reader(self)  # requests about documents
        self.sheet_used = ""  # the date of the worksheet "these" or "the first two" came from

    # ------------------------------------------------------------------ students
    def student(self, name: str) -> dict:
        return next(s for s in self.students if s["name"].strip().lower() == name.strip().lower())

    def _names(self, c: str) -> tuple[list[str], str]:
        """Roster names in a clause, and the clause with each replaced by {name}."""
        found: list[tuple[int, str]] = []
        for s in sorted(self.students, key=lambda s: -len(s["name"])):
            pat = re.compile(rf"(?<!\w){re.escape(s['name'].strip())}(?:'s|s')?(?!\w)", re.I)
            m = pat.search(c)
            if m:
                found.append((m.start(), s["name"]))
                c = pat.sub("{name}", c)
        return [n for _, n in sorted(found)], c

    def finder(self, name: str) -> Finder:
        k = (name, self.subject)
        if k not in self.finders:
            self.finders[k] = Finder(self.cat, self.student(name), self.ctx.ws, self.subject)
        return self.finders[k]

    def _need_student(self) -> list[str]:
        if self.who:
            return self.who
        if "@student" in self.ctx.answers:
            self.who = list(self.ctx.answers["@student"])
            return self.who
        act = [s["name"] for s in self.students if s.get("status") != "paused"]
        if len(act) == 1:
            self.who = act
            return act
        if not act:
            raise Unclear("there's nobody on your roster yet")
        raise Ask("Which student?", [{"label": n, "ids": [n]} for n in act], "@student", multi=False)

    # ------------------------------------------------------------------ session worksheets
    def sheet(self, name: str) -> Sheet | None:
        f = self.finder(name)
        dates = f.sheet_dates()
        if self.day:
            return f.sheet(self.day) if self.day in dates else None
        day = self.ctx.date
        if day and day in dates:
            return f.sheet(day)
        today = self.ctx.now.date().isoformat()
        past = [d for d in dates if d <= today]
        return f.sheet(past[0]) if past else None

    def pointed(self, name: str, single: bool = False) -> list[str]:
        """'these': what the last clause named, else the session worksheet's topics."""
        if self.last.get(name) and not self.day:
            return list(self.last[name])
        if single and self.actions and self.actions[-1]["op"] == "claude":
            raise Unclear("I can't tell what “it” is")  # it's whatever the part that couldn't be read was about
        sh = self.sheet(name)
        if sh and sh.ids:
            self.unmatched += [(name, h) for h in sh.unmatched if (name, h) not in self.unmatched]
            self.sheet_used = sh.date
            return sh.ids
        f = self.finder(name)
        key = f"@these {name}"
        if key in self.ctx.answers:
            return list(self.ctx.answers[key])
        if f.queue:
            raise Ask(f"Which topics? I don't have a worksheet for {name} to go by. These are queued:",
                      [{"label": f"{t} {self.cat.topics[t].title}", "ids": [t]} for t in dict.fromkeys(f.queue)], key)
        raise Unclear("I can't tell which topics you mean")

    # ------------------------------------------------------------------ phrases → ids
    def select(self, phrase: str, name: str) -> list[str]:
        ids = self._select(phrase, name)
        self.last[name] = ids
        return ids

    def _select(self, phrase: str, name: str) -> list[str]:
        f = self.finder(name)
        p = phrase.lower().replace("{name}", " ").strip(" .,:;")
        p = re.sub(r"\s+", " ", p)
        prev = None
        while prev != p:
            prev = p
            p = re.sub(r"[\s,]+(?:today|already|before|so far|yet|now|again|well|completely|fully|in (?:our|the|this|today's) (?:session|class)(?: today)?|"
                       r"on (?:his|her|their|the) (?:map|checklist|progress)|(?:for|in) (?:his|her|their|the) (?:current )?progress|with (?:him|her|them)|"
                       r"for (?:today|now|him|her|them)|(?:from|in|during) (?:the )?last session|last (?:session|time|week)|for|on|in|off)$", "", p).strip(" ,")
            p = re.sub(r"^(?:just|only|also|both|up|on|over|about|through with|with|off)\s+", "", p)
            p = re.sub(r"^(?:the )?topics? (?:of|on|about|like)\s+", "", p)
        if not p or re.search(r"\b(?:not|never|don't|dont|didn't|won't|shouldn't|can't|no|if|unless|maybe|might)\b", re.sub(r"\bbut not\b", "", p)):
            raise Unknown(phrase.strip() or "the topics")
        ex = re.match(r"^(.*?)\s*,?\s*\b(?:except(?: for)?|but not|besides|other than|apart from|excluding|minus|but)\b\s+(.+)$", p)
        if ex and ex.group(1).strip():
            base = self._select(ex.group(1), name)
            out = set(self._select(ex.group(2), name))
            return [t for t in base if t not in out]
        toks = re.findall(r"[a-z']+|\d[\d.]*", p)
        if toks and all(t in POINT_FILL for t in toks) and any(t in POINT or t in ("topics", "map", "queue") for t in toks):
            return self.pointed(name, single=p in ("it", "that", "that one", "this one"))
        if re.fullmatch(r"(?:the )?(?:rest|others?|remaining(?: ones| topics)?|other (?:ones|topics))(?: of (?:the |these |those )?(?:topics|them|it|these|those|worksheet|concepts))?", p):
            sh = self.sheet(name)
            base = sh.ids if sh else f.queue
            left = [t for t in base if t not in self.done.get(name, []) and t not in f.covered]
            if not left:
                raise Unclear("nothing is left on the worksheet")
            return left
        got = self._ordinal(p, name)
        if got is not None:
            return got
        m = re.match(r"^(?:these|those|this|the)\s+(?:topics?|concepts?|sections?)\s+(?:of|on|about|like|in)\s+(.+)$", p)
        if m:
            return self._select(m.group(1), name)
        m = re.match(r"^(?:everything|anything|all|all of it|all (?:the )?(?:topics|content|units))?\s*\b(before|prior to|leading up to|up to and including|"
                     r"up to|through|until|till|up until)\s+(.+)$", p)
        if m:
            return self._range(m.group(1), m.group(2), name)
        m = re.match(r"^(everything|all|all of|the rest|the remaining|the rest of|all the rest|whole|the whole|entire)?\s*"
                     r"(?:the )?(?:content|topics|progress|material|units|sections)?(?: (?:that's |we |he |she )?covered)?\s*(?:left )?(?:in|of|from|for|on)?\s*(?:the |his |her |all of )*(.+?)"
                     r"(?:'s|s')?\s*(?:content|topics|curriculum|material|map|course|progress)?$", p)
        if m:
            mid = f.map_named(m.group(2))
            if mid:
                ids = [t for t in self.cat.maps[mid].topic_ids() if t in self.cat.topics]
                new, key = [t for t in ids if t not in f.covered], f"@course {mid}"
                if key in self.ctx.answers:
                    return list(self.ctx.answers[key])
                if len(new) > 12 and not (m.group(1) and mid in f.map_ids):  # "check off SAT math": really the whole course?
                    raise Ask(f"All of {self.cat.maps[mid].name}? That's {len(new)} topics not covered yet.",
                              [{"label": f"Yes, all {len(new)}", "ids": ids}, {"label": "No, leave them", "ids": []}], key, multi=False)
                rest = bool(m.group(1) and re.search(r"rest|remaining", m.group(1)))
                return [t for t in ids if t not in f.covered] if rest else ids
            if m.group(1) and m.group(1).split()[0] in ("everything", "all", "whole", "entire", "the"):
                return f.named(m.group(2), self.ctx.answers)
        return f.named(p, self.ctx.answers)

    def _ordinal(self, p: str, name: str) -> list[str] | None:
        """'the first two topics', 'problem 2', 'the third', 'up to problem 2', '1 and 3'."""
        noun = r"(?:topics?|concepts?|problems?|ones?|sections?|parts?|things?|of them|of these|of those)"
        w = "|".join(_ORD)
        n = r"(\d+|" + "|".join(_NUM) + ")"
        sel = None
        rest = ""
        m = re.match(rf"^(?:the )?first {n}(?: {noun})?\b(.*)$", p)
        if m:
            sel, rest = ("head", number(m.group(1))), m.group(2)
        if not sel:
            m = re.match(rf"^(?:the )?last {n}(?: {noun})?\b(.*)$", p)
            if m:
                sel, rest = ("tail", number(m.group(1))), m.group(2)
        if not sel:
            m = re.match(rf"^(?:the )?last(?: {noun})?$", p)
            if m:
                sel = ("tail", 1)
        if not sel:
            m = re.match(rf"^(?:up to|through|until|till) (?:and including )?(?:problem|topic|number|#)\s*(\d+)\b(.*)$", p)
            if m:
                sel, rest = ("upto", int(m.group(1))), m.group(2)
        if not sel:
            m = re.match(rf"^(?:the )?((?:{w})(?:(?:\s*,\s*|\s+and\s+|\s*,\s*and\s+)(?:the )?(?:{w}))*)(?: {noun})?\b(.*)$", p)
            if m:
                sel, rest = ("pick", [_ORD[x] for x in re.findall(rf"\b(?:{w})\b", m.group(1))]), m.group(2)
        if not sel:
            m = re.match(r"^(?:problems?|topics?|numbers?|#s?|nos?\.?)\s*((?:\d+)(?:\s*(?:,|and|&|-|–|to|through)\s*(?:and )?\d+)*)(.*)$", p)
            if m:
                nums: list[int] = []
                for a, b in re.findall(r"(\d+)(?:\s*(?:-|–|to|through)\s*(\d+))?", m.group(1)):
                    nums += list(range(int(a), int(b or a) + 1))
                sel, rest = ("pick", nums), m.group(2)
        if not sel and re.fullmatch(r"\d{1,2}(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*&\s*)\d{1,2})*", p) and self.sheet(name):
            sel = ("pick", [int(x) for x in re.findall(r"\d+", p)])  # "we only did 1 and 2"
        if not sel:
            return None
        sh = self.sheet(name)
        if not sh:
            f = self.finder(name)
            items = [(i, "", [t]) for i, t in enumerate(dict.fromkeys(f.queue), 1)]
        else:
            items = sh.items
            self.sheet_used = sh.date
            if not items[0][2] and re.search(r"(equation|theorem|formula)s?\s+(page|sheet)", items[0][1], re.I) and "problem" not in p:
                items = [(i, h, t) for i, (_, h, t) in enumerate(items[1:], 1)]  # a formula page isn't a topic
        if not items:
            raise Unknown(p)
        kind, v = sel
        if kind == "head":
            got = items[:v]
        elif kind == "tail":
            got = items[-v:]
        elif kind == "upto":
            got = [x for x in items if x[0] <= v]
        else:
            by = {x[0]: x for x in items}
            if any(i not in by for i in v):
                raise Unknown(p)
            got = [by[i] for i in v]
        ids = list(dict.fromkeys(t for _, _, ts in got for t in ts))
        if any(not ts for _, _, ts in got):
            missing = next(h for _, h, ts in got if not ts)
            raise Unclear(f"“{missing}” on the worksheet doesn't match a topic on the map")
        extra = re.sub(r"^\s*(?:of|on|about|from|,|:|-)?\s*", "", rest).strip(" ,.")
        if extra and not all(x in POINT_FILL for x in re.findall(r"[a-z']+", extra)):
            # 'the first topic of graphing functions' / 'problem 2, ellipses': must agree with the pick
            f = self.finder(name)
            q = f.rank(extra, ids)
            if not q or q[0][0] < 0.45:
                raise Unknown(p)
        return ids

    def _range(self, how: str, what: str, name: str) -> list[str]:
        f = self.finder(name)
        anchor = f.named(what, self.ctx.answers)
        order = next((self.cat.maps[m].topic_ids() for m in f.map_ids if anchor[0] in self.cat.maps[m].topic_ids()), None)
        if order is None:
            raise Unknown(what)
        idx = [order.index(t) for t in anchor if t in order]
        before = [t for t in order[: min(idx)] if t in self.cat.topics]
        incl = [t for t in order[: max(idx) + 1] if t in self.cat.topics]
        key = f"@incl {what}"
        if key in self.ctx.answers:
            return list(self.ctx.answers[key])
        fixed = before if how in ("before", "prior to", "leading up to") else incl if how in ("through", "up to and including") else None
        if fixed is not None:
            new = [t for t in fixed if t not in f.covered]
            if len(new) <= 12:
                return fixed
            a, b = self.cat.topics[new[0]], self.cat.topics[new[-1]]
            raise Ask(f"That's {len(new)} topics not covered yet, from {a.title} ({a.id}) to {b.title} ({b.id}). All of them?",
                      [{"label": f"Yes, all {len(new)}", "ids": fixed}, {"label": "No, leave them", "ids": []}], key, multi=False)
        raise Ask(f"Does “{how} {what.strip()}” include {what.strip()} itself?",
                  [{"label": f"Yes, include it ({len(incl)} topics)", "ids": incl},
                   {"label": f"No, stop before it ({len(before)} topics)", "ids": before}], key, multi=False)

    # ------------------------------------------------------------------ the message
    def _graded(self, text: str) -> list[dict] | None:
        """'Grade the eval:' and then the answers, one to a line."""
        m = re.match(r"^\s*(?:please |can you |could you )*(?:grade|mark|score|check)\b([^\n:]{0,90})[:\n](.*)$", text, re.I | re.S)
        if not m or not re.search(r"(?m)^\s*#?\d{1,2}\s*[.):]", m.group(2)) or self.ctx.attachments:
            return None
        named, head = self._names(m.group(1))
        self.who = named or self.who
        doc = next(iter(self.reader.docs(head.lower())), "Eval")
        if doc == "Guided":
            return None
        try:
            return [grading.action(self.ctx, self.cat, self.student(self._need_student()[0]), m.group(2), doc)]
        except Unclear as e:
            return [{"op": "claude", "text": m.group(0).split("\n")[0].strip(" :"), "why": str(e)}]

    def _r_grade(self, c, low, q):
        """'She missed 4 and 7 on the eval', 'his homework answers were perfect'"""
        if q or self.ctx.attachments or not (self.ctx.kind == "feedback" or re.search(rf"\b(?:he|she|they|his|her|their|\{{name\}})\b|^(?:missed|got|aced|all|every|perfect)\b", low)):
            return False
        docs = [k for k in self.reader.docs(low) if k != "Guided"]
        if re.search(r"\b(?:sessions?|class(?:es)?|weeks?|days?|lessons?|topics?|minutes?|tests?|exams?|quiz at school)\b", low) or not (docs or re.search(r"\b(?:questions?|problems?|numbers?)\b|#\d", low)) \
                or re.match(MAKE_FIRST, low) or grading.missed(low) is None:
            return False
        self.actions.append(grading.action(self.ctx, self.cat, self.student(self._need_student()[0]), c, docs[0] if docs else "Eval"))
        return True

    def parse(self, text: str) -> list[dict]:
        got = self._graded(text)
        if got is not None:
            return got
        cl = clauses(text, [s["name"].strip() for s in self.students])
        # "Update progress. We only covered the first two": the bare request waits for the details.
        late = [c for c in cl if self._bare_advance(c)]
        for raw in [c for c in cl if c not in late] + late:
            named, c = self._names(raw)
            if named:
                self.who = named
            both = r"\{name\}(?:\s*(?:,\s*and|,|and|&)\s*\{name\})+"  # "Ana and Ben"
            c = re.sub(both, "{name}", c)
            if MAYBE.match(c) or c.count("{name}") > 1 and len(named) > 1:  # "slope for Ana, midpoints for Ben": who gets what?
                self._claude(raw)
                continue
            self._subject_in(c)
            self._clause(raw, c)
        for n, h in self.unmatched:
            self._do(op="say", text=f"“{h}” on {n}'s worksheet doesn't match a topic on the map, so I left it out.")
        return self.actions

    def _bare_advance(self, raw: str) -> bool:
        low = _strip_polite(self._names(raw)[1]).lower()
        return bool(re.match(r"^(?:update|fill out|fill in|do|log)\s+(?:the |his |her |their |\{name\} )?(?:progress|feedback|map|checklist)\b", low))

    def _subject_in(self, c: str) -> None:
        """For a student with several subjects: 'for physics, …' narrows the message to that one."""
        for n in self.who[:1]:
            try:
                ents = maps.subject_entries(self.student(n))
            except StopIteration:
                return
            if len(ents) > 1:
                low = maps._norm(c)
                hits = [e["subject"] for e in ents if any(re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", low)
                                                          for p in maps._title_words(self.cat, e))]
                if len(hits) == 1:
                    self.subject = hits[0]

    def _do(self, **a) -> None:
        self.actions.append(a)

    def _claude(self, raw: str, why: str = "") -> None:
        self._do(op="claude", text=raw.strip(), why=why)

    def _clause(self, raw: str, c: str) -> None:
        q = c.endswith("?")
        full = _strip_polite(c.rstrip("?").strip())
        full = re.sub(r"^(?:for|with|about|on)\s+\{name\}\s*[,:]?\s*", "", full, flags=re.I)
        if self.subject:
            full = re.sub(r"^(?:for|in|on)\s+[^,]{2,30}[,:]\s*", "", full, flags=re.I)
        full = re.sub(r"^((?:on |the )?(?:\w+ (?:days?|weeks?) ago|yesterday|last (?:session|time|week|class|\w+day)|\w+day)),?\s+((?:what|which|did|have|how|when|who)\b.*)$",
                      r"\2 \1", _strip_polite(full), flags=re.I)  # "Two weeks ago, what did we cover?"
        c = _no_reason(full)
        low = c.lower()
        if not low or low in ("{name}", "thanks", "thank you", "ok", "yes", "no", "great", "nothing", "perfect"):
            return
        self.day = None
        for rule in (self._r_undo, self._r_prep, self._r_grade, self._r_note, self._r_session, self._r_student, self._r_docs, self._r_question,
                     self._r_claude, self._r_advance, self._r_uncover, self._r_cover, self._r_queue, self._r_lesson):
            try:
                if rule(c, low, q or bool(QUESTION.match(low))):
                    return
            except Unknown as e:
                self._claude(raw, str(e) if isinstance(e, Unclear) else f"nothing on the map matches “{e}”" if str(e) else "")
                return
        self._claude(raw)

    # ------------------------------------------------------------------ rules: each returns True when it took the clause
    def _r_undo(self, c, low, q):
        if re.match(r"^(?:please )?(?:don't|do not|dont) (?:change|touch|update|make (?:any )?changes|edit|mess with)\b", low) and len(low) < 90:
            return True  # nothing is changed that isn't asked for
        if re.fullmatch(r"(?:undo|undo (?:that|this|it|the last (?:one|change))|revert(?: that| it)?|put (?:that|it) back|never ?mind,? undo(?: that)?)", low):
            self._do(op="undo")
            return True
        if re.fullmatch(r"(?:help|what can (?:you|i) (?:do|ask|say)(?: here| offline| without (?:claude|internet))?|commands|options)", low):
            self._do(op="help")
            return True

    def _r_prep(self, c, low, q):
        m = re.match(r"^(?:prep(?:are)?|plan)(?:\s+(?:for|everyone|everybody|all|the|my|sessions?|students?|classes))*(?:\s+(.*))?$", low)
        if not m or q:
            return False
        day, rest = find_date(m.group(1) or "today", self.ctx.now.date())
        if re.sub(r"\{name\}|\b(?:for|and|'s|s|session|sessions|the|my|students?)\b|[,.]", " ", rest).strip():
            return False
        only = [self.who[0]] if "{name}" in low or (self.who and not (m.group(1) or "").strip()) else []
        self._do(op="plan", date=(day or self.ctx.now.date()).isoformat(), only=only)
        return True

    def _r_note(self, c, low, q):
        F = r"(weakness(?:es)?|strengths?)"
        m = re.match(rf"^(?:add|note|put|log|record)?\s*(?:an?|as an?|new|this|another)?\s*(?:to|in|under|for|as)?\s*(?:his|her|their|the|\{{name\}})?\s*{F}\s*[:\-–]\s*(.+)$", c, re.I) \
            or re.match(rf"^(?:his|her|their|\{{name\}}|the|one|a|main|biggest)?\s*(?:main |biggest )?{F}\s+(?:is|are)\s+(?:still\s+)?(.+)$", c, re.I)
        if m and not q:
            field, text = m.group(1), m.group(2)
        else:
            m = re.match(rf"^(?:add|put|note|log|record)\s+[\"']?(.+?)[\"']?\s+(?:to|in|under|as an?|on)\s+(?:his|her|their|the|\{{name\}})?\s*{F}$", c, re.I)
            if m:
                field, text = m.group(2), m.group(1)
                if re.fullmatch(r"(?:this|that|it|these|those|them)", text.strip(), re.I):
                    return False
            else:
                m = re.match(r"^(?:he|she|they|\{name\})\s+(?:is |are |was )?(?:still |also |really |kind of |a little |pretty |now )*"
                             r"(struggl(?:es|ed|ing)|has (?:trouble|a hard time|difficulty)|had (?:trouble|a hard time|difficulty)|gets confused|got confused|is weak|is shaky|shaky|weak|"
                             r"understands|understood|mastered|is strong|strong|is solid|solid|is great|did great|did well|does well|is good|is comfortable|comfortable|confident|is confident)\s+"
                             r"(?:with|on|at|in|about|by|using)?\s*(.+)$", c, re.I)
                if not m or q:
                    return False
                good = re.match(r"^(understand|understood|master|is strong|strong|is solid|solid|is great|did|does|is good|is comf|comf|conf|is conf)", m.group(1), re.I)
                field = "strengths" if good else "weaknesses"
                topic = m.group(2).strip(" .")
                if re.match(r"^(?:all|these|this|everything|it|them|that|what|so far|job|overall|again)\b", topic, re.I) \
                        or not find_date(topic, self.ctx.now.date())[1].strip():
                    return False  # "she did great today" names no topic
                text = ("Solid on " if good else "Struggles with ") + topic
        text = text.strip(" .\"'").replace("{name}", self.who[0] if self.who else "the student")
        if len(text) < 3:
            return False
        for n in self._need_student():
            self._do(op="note", student=n, field="strengths" if field.lower().startswith("s") else "weaknesses", text=text[0].upper() + text[1:] + ".")
        return True

    def _r_session(self, c, low, q):
        if q and not re.match(r"^(?:add|schedule)\b", low):
            return False
        add = re.match(r"^(?:add|schedule|create|book|put in|set up|new|make)\s+(?:an?\s+|another\s+)?(?:\w+[- ]?(?:hour|minute)\s+)?(?:session|class|meeting|appointment)\b(.*)$", low) \
            or re.match(r"^(?:i have|i've got|i got|there's|there is|we have|got)\s+(?:an?\s+|another\s+)?(?:session|class|meeting|appointment)\b(.*)$", low) \
            or re.match(r"^(?:schedule|book)\s+\{name\}(.*)$", low) \
            or re.match(r"^session (?:with|for) \{name\}(.*)$", low)
        rem = re.match(r"^(?:cancel|remove|delete|drop|take off)\s+(?:the\s+|my\s+|our\s+)?(.*?)\b(?:session|class|meeting|appointment)\b(.*)$", low)
        if rem and not add:
            body = f"{rem.group(1)} {rem.group(2)}"
            day, left = find_date(body, self.ctx.now.date())
            t = find_times(left)
            left = re.sub(r"\{name\}|'s|\b(?:next|with|for|on|at|the|my|our|this|upcoming|week|off|from|calendar|schedule|his|her|their)\b|[,.]", " ", t[3] if t else left)
            if left.strip():
                return False  # "remove slope from next session" is about the topic
            if "next" in body and day is None:
                day = None
            for n in self._need_student():
                self._do(op="remove_session", student=n, date=day.isoformat() if day else "")
            return True
        if not add:
            return False
        day, rest = find_date(c, self.ctx.now.date())
        t = find_times(rest)
        if not t:
            raise Unclear("it needs a time, like “tomorrow 3–4:30pm”")
        start, end, assumed, rest = t
        left = re.sub(r"\{name\}|\b(?:add|schedule|create|book|put|in|set|up|new|make|a|an|another|session|class|meeting|appointment|i|have|i've|got|there's|there|is|we|"
                      r"with|for|on|at|from|to|the|my|and|of|" + "|".join(re.escape(w) for e in (maps.subject_entries(self.student(self.who[0])) if self.who else [])
                                                                             for w in maps._norm(e["subject"]).split()) + r")\b|[,.:\-–]", " ", rest.lower())
        if left.strip():
            return False
        for n in self._need_student():
            self._do(op="add_session", student=n, date=(day or self.ctx.now.date()).isoformat(), dated=bool(day), start=start, end=min(end, 24 * 60 - 1),
                     assumed=assumed, subject=self.subject)
        return True

    def _r_student(self, c, low, q):
        m = re.match(r"^(?:pause|put on hold)\s+\{name\}(?:'s)?(?: sessions?| for now)?$", low) or re.match(r"^\{name\} is (?:paused|on (?:a )?(?:break|hold))(?: for now)?$", low)
        if m:
            for n in self._need_student():
                self._do(op="status", student=n, value="paused")
            return True
        m = re.match(r"^(?:resume|unpause|reactivate|restart)\s+\{name\}$", low) or re.match(r"^\{name\} is (?:back|active)(?: again)?$", low)
        if m:
            for n in self._need_student():
                self._do(op="status", student=n, value="active")
            return True
        m = re.match(r"^(?:turn|switch|set)\s+(?:the )?(?:homework|hw)\s+(on|off)(?: for \{name\})?$", low) \
            or re.match(r"^(?:turn|switch|set)\s+(on|off)\s+(?:the )?(?:homework|hw)(?: for \{name\})?$", low) \
            or re.match(r"^(stop|always|never)\s+(?:give|giving|assign|assigning)\s+(?:\{name\}|him|her|them)?\s*(?:homework|hw)$", low)
        if m:
            for n in self._need_student():
                self._do(op="hw", student=n, value=m.group(1) in ("on", "always"))
            return True
        if re.fullmatch(r"(?:there(?:'s| is| was) )?no (?:homework|hw)(?: (?:for|this time|today|tonight|needed|assigned|this week)(?: \{name\}| him| her| them)?)*", low):
            self._do(op="say", text="No homework made.")
            return True
        m = re.match(r"^(?:change|switch|set|update|move)\s+(?:\{name\}|his|her|their|him|them)?\s*(?:subject|course|class|topic)?\s*(?:over )?to\s+(.+)$", low)
        if m and (re.search(r"subject|course|class", low) or self._subject_name(m.group(1))):
            new = self._subject_name(m.group(1))
            if not new:
                raise Unclear(f"there's no subject called “{m.group(1)}”")
            for n in self._need_student():
                self._do(op="subject", student=n, value=new)
            return True

    def _subject_name(self, text: str) -> str | None:
        k = maps._norm(text).strip()
        for m in maps.summary(self.cat):
            if m["kind"] == "default" and k in {maps._norm(s).strip() for s in [m["name"], *m["subjects"]]}:
                return m["subjects"][0]
        return None

    def _r_docs(self, c, low, q):
        T = {"guided": ["Guided"], "worksheet": ["Guided"], "eval": ["Eval", "Eval_Answers"], "evaluation": ["Eval", "Eval_Answers"], "quiz": ["Eval", "Eval_Answers"],
             "homework": ["Homework", "Homework_Answers"], "hw": ["Homework", "Homework_Answers"], "documents": None, "documents ": None, "files": None, "pdfs": None}
        m = re.match(r"^(?:show|open|pull up|find|get|bring up|see|where(?:'s| is| are)|give)\s+(?:me\s+)?(.*)$", low)
        if not m or re.search(r"\b(?:lesson|new|another|similar|question|problem|example|about|graph)s?\b", low):
            return False
        body = m.group(1)
        day, body = find_date(body, self.ctx.now.date(), past=True)
        words = [w for w in re.findall(r"[a-z{}]+", body) if w not in {"the", "his", "her", "their", "{name}", "s", "from", "for", "of", "me", "last", "latest", "previous",
                                                                      "session", "sessions", "time", "most", "recent", "week", "weeks", "week's", "and", "answers", "answer", "key", "my", "all", "old"}]
        kinds = [w for w in words if w in T]
        if not kinds or len(kinds) != len(words):
            return False
        want: list[str] = []
        for w in kinds:
            want += T[w] or ["Guided", "Eval", "Eval_Answers", "Homework", "Homework_Answers"]
        for n in self._need_student():
            self._do(op="docs", student=n, types=list(dict.fromkeys(want)), date=day.isoformat() if day else (self.ctx.date or ""))
        return True

    def _r_question(self, c, low, q):
        today = self.ctx.now.date()
        ask = q or low.startswith(("show", "tell", "list", "give me", "my schedule", "today's schedule", "progress for", "progress on", "status"))
        # schedule
        if (ask or len(low.split()) <= 4) and (re.search(r"\b(?:when(?:'s| is| do| are)?|what time)\b.*\b(?:session|see|meet|have|teach|tutor|class)\b", low) or (
                re.search(r"\b(?:who|whom)\b.*\b(?:have|see|seeing|teach|teaching|tutor|tutoring|today|tomorrow|next|coming)\b", low)) or (
                re.search(r"\b(?:schedule|calendar)\b", low) and (ask or len(low.split()) <= 4)) or re.search(r"\b(?:what|how many|any|which)\b.*\bsessions?\b.*\b(?:today|tomorrow|week|have|left)\b", low) or (
                re.fullmatch(r"(?:what's|whats|what is|what do i have) (?:on |going on )?(?:for )?(?:today|tomorrow|this week|next week|(?:on )?\w+day)", low))):
            day, _ = find_date(low, today)
            names = self._names_only(c)
            nxt = bool(re.search(r"\bnext\b", low)) and not re.search(r"next week", low) and day is None
            span = "week" if re.search(r"\bweek\b", low) else "next" if nxt or names and day is None else "day" if day else "week" if "calendar" in low else "day"
            self._do(op="schedule", student=self.who[0] if names else "", date=(day or today).isoformat(), span=span)
            return True
        if not ask:
            return False
        if re.search(r"\blessons?\b", low) and not re.search(r"\bnext lesson\b", low):
            return False  # the lesson rule
        # what did the worksheet cover on a date
        m = re.search(r"\bwhat (?:did|have|had|was|were|topics did)\b.*\b(?:cover(?:ed)?|do|did|done|go over|went over|work(?:ed)? on|teach|taught|learn(?:ed)?)\b", low)
        if m:
            day, rest = find_date(low, today, past=True)
            last = re.search(r"\blast (?:session|time|class|week|lesson)\b", low)
            if day or last:
                for n in self._need_student():
                    self._do(op="covered_on", student=n, date=day.isoformat() if day else "last")
                return True
            if re.search(r"\b(?:have|had)\b|so far", low):
                for n in self._need_student():
                    self._do(op="progress", student=n, subject=self.subject, show="done")
                return True
            for n in self._need_student():
                self._do(op="covered_on", student=n, date=self.ctx.date or "last")
            return True
        # weaknesses, strengths, overview
        if re.search(r"\b(?:weakness(?:es)?|strengths?|struggl\w+|weak|good at|shaky)\b", low) or re.fullmatch(
                r"(?:tell me about|show me|show|how(?:'s| is|s)|who is|what about)\s+(?:\{name\}|he|she|they|him|her)(?: doing| going| so far)*", low):
            for n in self._need_student():
                self._do(op="card", student=n)
            return True
        # is X covered?
        m = re.match(r"^(?:have|has|had|did|do|does|is|are|was|were)\s+(?:we|he|she|they|i|\{name\})?\s*(?:already |ever |actually |even |yet )*"
                     r"(?:covered|cover|done|do|finished|finish|learned|learn|taught|teach|gone over|gotten to|get to|seen|know|knows|been taught|completed)?\s*(.+?)"
                     r"\s*(?:yet|already|before|covered|done|finished|checked off|ticked|with (?:him|her|them|\{name\})|for \{name\})*$", low)
        if m and re.search(r"\b(?:cover|covered|done|finish|finished|learn|learned|taught|gone over|gotten to|get to|know|checked off|ticked|completed|do)\b", low):
            for n in self._need_student():
                f = self.finder(n)
                what = m.group(1)
                mm = re.match(r"^(?:everything|all|all of it|the whole|all of)\s*(?:in|of|from|for)?\s*(.*)$", what)
                mid = f.map_named(mm.group(1) if mm and mm.group(1) else what)
                if mid:
                    self._do(op="progress", student=n, map=mid, subject=None, show="left")
                else:
                    try:
                        ids = self.select(what, n)
                    except Ask as a:  # a question about several topics: answer for all of them
                        if a.key.startswith("@"):
                            raise
                        ids = list(dict.fromkeys(t for o in a.options for t in o["ids"]))
                    self._do(op="is_covered", student=n, ids=ids, what=what.replace("{name}", n))
            return True
        # progress
        if re.search(r"\b(?:how far|how much|progress|what's left|whats left|what is left|left to (?:cover|do|teach)|how many topics|haven't (?:we|he|she) (?:covered|done)|remaining|percent)\b", low):
            mid = None
            for n in self._need_student():
                f = self.finder(n)
                mm = re.search(r"\b(?:in|of|on|for|from|through)\s+(?!\{name\})(.+?)$", low)
                if mm:
                    mid = f.map_named(re.sub(r"\s*(?:for|with) \{name\}$", "", mm.group(1)).strip())
                self._do(op="progress", student=n, map=mid, subject=self.subject,
                         show="left" if re.search(r"left|haven't|remaining", low) else "both")
            return True
        # what's next
        if re.search(r"\b(?:next|queued?|planned|coming up)\b", low) and re.match(r"^(?:what|which|show|list|tell|how about)", low):
            m = re.search(r"\bnext (\d+|two|three|four|five|six|seven|eight|nine|ten)\b", low)
            for n in self._need_student():
                self._do(op="next", student=n, subject=self.subject, n=min(number(m.group(1)) if m else 4, 15))
            return True
        if re.match(r"^what should (?:we|i) (?:cover|do|teach|work on)(?: (?:next|today|tomorrow|now|in this session|this session))?(?: with \{name\}| for \{name\})?$", low):
            for n in self._need_student():
                self._do(op="next", student=n, subject=self.subject, n=4)
            return True
        # find topics
        m = re.match(r"^(?:which|what|show me|list|give me) (?:the )?topics? (?:are |is |cover |covers |teach |teaches |do we have )?(?:about|on|cover|covers|for|in|with|related to|that cover|that teach)\s+(.+)$", low)
        if m:
            for n in (self.who or [""]):
                self._do(op="find", student=n, text=m.group(1))
            return True
        return False

    def _names_only(self, c: str) -> bool:
        return "{name}" in c

    def _r_claude(self, c, low, q):
        """Anything that writes or changes a document."""
        if re.search(rf"\b(?:to|for|in|on)\s+(?:the\s+)?(?:{NEXT}|queue)\b.*$|\b(?:strengths?|weakness(?:es)?)\b", low):
            return False
        if self.reader.rule(c, low, q):
            return True
        if re.search(DOC, low) and re.search(MAKE, low):
            self._claude(c.replace("{name}", self.who[0] if self.who else ""))
            return True
        return False

    def _r_advance(self, c, low, q):
        """'update progress to what comes next', 'update feedback to cover what is next'."""
        m = re.match(r"^(?:update|fill out|fill in|do|log)\s+(?:the |his |her |their |\{name\} )?(?:progress|feedback|map|checklist|queue)(?:\s+(?:on|for) (?:progress|\{name\}))?\s*(.*)$", low)
        if not m or q:
            return False
        tail = re.sub(r"^(?:to|with|and|so that|so|for)\s+(?:teach|cover|do|include|show|reflect|match|have)?\s*", "", m.group(1)).strip()
        if tail and not FILL_NEXT.match(tail):
            return False
        for n in self._need_student():
            f = self.finder(n)
            sh = self.sheet(n)
            open_ = [t for t in (sh.ids if sh else []) if t not in f.covered and t not in self.done.get(n, [])]
            key = f"@advance {n}"
            if open_ and key not in self.ctx.answers and n not in self.done:
                titles = ", ".join(self.cat.topics[t].title for t in open_[:4]) + (f" and {len(open_) - 4} more" if len(open_) > 4 else "")
                raise Ask(f"Check off the topics on {n}'s {_day(sh.date)} worksheet first? ({titles})",
                          [{"label": "Yes, check them off", "ids": open_}, {"label": "No, just queue what's next", "ids": ["-"]}], key, multi=False)
            pick = [t for t in self.ctx.answers.get(key, []) if t != "-"]
            if pick:
                self._cover(n, pick)
            self._do(op="queue", student=n, subject=self.subject, mode="fill", ids=[], n=4)
        return True

    def _cover(self, n: str, ids: list[str]) -> None:
        self.done.setdefault(n, [])
        new = [t for t in ids if t not in self.done[n]]
        self.done[n] += new
        if new:  # "we've done these. Check them off" says it twice
            self._do(op="cover", student=n, ids=new, sheet=self.sheet_used)
        self.sheet_used = ""

    def _r_uncover(self, c, low, q):
        if q:
            return False
        m = re.match(r"^(?:uncheck|untick|unmark|un-check)\s+(?:off\s+)?(.+?)(?:\s+off)?$", low) or re.match(r"^mark\s+(.+?)\s+as\s+(?:not (?:covered|done|taught)|uncovered)$", low)
        if m:
            for n in self._need_student():
                self._do(op="uncover", student=n, ids=self.select(m.group(1), n))
            return True
        m = re.match(rf"^(?:{SUBJ}\s+)?(?:just\s+)?(?:didn't|did not|haven't|have not|never|couldn't)\s+(?:actually |really |quite |even )*"
                     r"(?:cover|covered|get to|got to|gotten to|reach|reached|finish|finished|do|done|go over|get through|teach)\s+(.+)$", low)
        if m:
            what = m.group(1)
            if re.search(r"\b(?:guided worksheet|worksheet|homework|eval\w*|quiz)\b", what) and not re.search(r"\btopics?\b", what):
                what = "these topics"
            for n in self._need_student():
                self._do(op="keep", student=n, subject=self.subject, ids=self.select(what, n))
            self.last = {}  # 'didn't cover these; just covered X': X isn't 'these'
            return True
        m = re.match(rf"^(?:{SUBJ}\s+)?(?:i )?(?:don't|do not)\s+(?:think |believe )?(?:we |i |he |she )?(?:need|have|want)(?: to)?\s+(?:cover|do|teach|go over|review)\s+(.+)$", low) \
            or re.match(rf"^(?:let's not|don't|do not|skip|we (?:won't|will not|can skip|should skip|aren't going to))\s+(?:cover |do |teach |go over |review |include |queue )?(.+?)(?:\s+(?:for |in |during |on )?{NEXT})?$", low)
        if m and not re.match(r"(?:check|tick|mark|change|touch|make|create|worry|add|update|put|let|remove|delete|forget|think|know)\b", m.group(1)) and not re.search(PAPER, m.group(1)):
            for n in self._need_student():
                self._do(op="unqueue", student=n, subject=self.subject, ids=self.select(m.group(1), n))
            return True

    def _r_cover(self, c, low, q):
        if q:
            return False
        pats = (
            r"^(?:check|tick|cross|mark)\s+off\s+(?P<x>.+)$",
            r"^(?:check|tick|cross|mark|knock)\s+(?P<x>.+?)\s+(?:all )?off(?:\s+(?:on|in|for|from|as) .{0,40})?$",
            r"^mark\s+(?P<x>.+?)\s+(?:as |all )*(?:covered|done|complete|completed|finished|taught|mastered)$",
            rf"^(?:{SUBJ}{AUX}\s*)?(?:just |already |only |finally )*(?:finished|completed|covered|done|did|went over|gone over|got through|gone through|went through|wrapped up|mastered|learned|"
            rf"taught)\s+(?:covering |with |up |learning |teaching )?(?P<x>.+)$",
            rf"^(?:{SUBJ}){AUX}\s*(?:knows?|mastered)\s+(?P<x>.+)$",
            rf"^(?:{SUBJ})\s*(?:'re|'s| is| are|'m| am)\s+(?:already |way |well |all )*(?:beyond|past|done with|finished with|through with)\s+(?P<x>.+)$",
            r"^(?P<x>.+?)\s+(?:is|are|was|were)\s+(?:already |all )*(?:done|covered|finished|complete|completed|mastered)$",
        )
        for p in pats:
            m = re.match(p, low)
            if m:
                x = m.group("x")
                break
        else:
            return False
        if re.fullmatch(r"(?:great|well|good|okay|fine|bad|poorly|amazing).{0,20}", x):
            return False  # "she did great"
        if re.match(r"^(?:only |just )?(?:about |around )?(?:half|part|parts|some|most|a (?:bit|little|part|few)|the (?:start|beginning|intro|basics|first (?:half|part)|easy|easier))\b", x):
            return False  # partly covered isn't covered
        day, bare = find_date(x, self.ctx.now.date(), past=True)
        if day and re.search(r"\btomorrow\b|\bnext\b", x):
            return False  # not yet
        if day and bare:  # "we covered slope two weeks ago", "check off last Tuesday's topics"
            x = bare
            self.day = day.isoformat() if day != self.ctx.now.date() else None
        only = bool(re.search(r"\bonly\b", low))
        for n in self._need_student():
            ids = self.select(x, n)
            self._cover(n, ids)
            if only:  # 'we only covered the first two': the others on the sheet weren't reached
                sh = self.sheet(n)
                rest = [t for t in (sh.ids if sh else []) if t not in ids and t not in self.finder(n).covered]
                if rest and set(ids) & set(sh.ids):
                    self._do(op="keep", student=n, subject=self.subject, ids=rest)
        return True

    def _r_queue(self, c, low, q):
        if q:
            return False
        if re.fullmatch(r"(?:clear|empty|reset)\s+(?:the |his |her |their |\{name\} )?(?:queue|next session|cover next(?: session)?)(?: list)?", low):
            for n in self._need_student():
                self._do(op="queue", student=n, subject=self.subject, mode="only", ids=[])
            return True
        m = re.match(rf"^(?:remove|drop|take|skip|cut|delete)\s+(.+?)\s*(?:off|from|for|in|out of)?\s+(?:{NEXT}|(?:the |his |her |their )?(?:queue|next session list|cover next(?: session)?(?: list)?|list))$", low)
        if m:
            for n in self._need_student():
                self._do(op="unqueue", student=n, subject=self.subject, ids=self.select(m.group(1), n))
            return True
        x, mode = None, "front"
        V = r"(?:let's |lets |let us |we(?:'ll| will| should| can|'re going to| are going to)? |i(?:'ll| will| want to|'d like to| would like to)? |want to |plan to |please |also |just |only |then |cover |do |teach |start (?:with |on )?|begin (?:with )?|focus on |go over |go into |work on |review |prioritize |continue (?:with |on )?|look into |learn )*"
        m = re.match(rf"^(?:for |in |during |on )?{NEXT}\s*[,:]?\s*(?P<v>{V})(?P<x>.+)$", low)
        if m:
            x = m.group("x")
        if not x:
            m = re.match(rf"^(?P<v>(?:let's |we'll |just |also )?(?:queue|plan|put|add|save|keep|leave|hold|push|move|include)\s+(?:up |off )?|{V})(?P<x>.+?)\s*,?\s*(?:for|to|in|on|at|until|till)?\s*(?:the (?:start|beginning|top) of |(?:his|her|their|\{{name\}}) )?"
                         rf"(?:{NEXT}|(?:the |his |her |their |\{{name\}} )?(?:queue|next session(?: list)?|cover next(?: session)?(?: list)?))$", low)
            if m:
                x = m.group("x")
        if not x:
            m = re.match(r"^(?P<v>queue(?: up)?|plan(?: on)?(?: to)?(?: cover| do| teach)?)\s+(?P<x>.+)$", low)
            if m:
                x = m.group("x")
        if not x:
            m = re.match(rf"^(?P<v>let's |lets |let us |today[, ]+(?:let's |we(?:'ll| will)? )?)(?:just |also |now |only )*(?:do|cover|change (?:topics? )?to|switch to|look into|work on|start(?: with| on)?|go into|learn|teach|begin(?: with)?|move on to|go over|review)\s+(?P<x>.+?)(?:\s+(?:today|this session|now|for today))?$", low)
            if m:
                x = m.group("x")
        if not x:
            m = re.match(rf"^(?P<v>)(?:cover|teach|do|start|move on to|go into|go on to)\s+(?P<x>.+)$", low)
            if m and FILL_NEXT.match(m.group("x")):
                x = m.group("x")
            else:
                x = None
        cont = False
        if not x and self.actions and self.actions[-1]["op"] == "queue":  # "review inverses, then go into domains"
            m = re.match(r"^(?P<v>)(?:go (?:on |back )?(?:in)?to|move on to|continue (?:with|to|on to)|cover|do|teach|review|finish with|end with|go over)\s+(?P<x>.+)$", low)
            if m:
                x, cont = m.group("x"), True
        if not x:
            return False
        v = (m.group("v") or "").strip()
        x = re.sub(r"^(?:to |on )?(?:cover|do|teach|go over|review|go into|start with|focus on)\s+", "", re.sub(r"^to\s+", "", x))
        x = re.sub(r"\s+(?:at the (?:start|beginning)|first|to start|sequentially)$", "", x).strip()
        x = re.sub(r"\s+(?:today|for|to|in)$", "", x).strip()
        fill = FILL_NEXT.match(x)
        if re.search(PAPER, x) and not re.search(r"\b(?:everything|all)\b.*\b(?:in|on)\b", x) and not re.match(r"^(?:the )?(?:rest|first|second|third|fourth|last|problems? \d)", x):
            return False
        if re.match(r"^(?:add|also|include|keep|save|leave|hold|push)\b", v) or re.search(r"\balso\b", v):
            mode = "append"
        if cont:
            mode = "append"
        if re.search(r"\bonly\b|\bjust\b", v):
            mode = "only"
        if re.match(r"^(?:save|keep|leave|hold|push)\b", v):
            mode = "front"
        for n in self._need_student():
            if fill:
                self._do(op="queue", student=n, subject=self.subject, mode="fill", ids=[], n=number(fill.group("n") or "") or 4)
            else:
                self._do(op="queue", student=n, subject=self.subject, mode=mode, ids=self.select(x, n), n=0)
        return True

    def _r_lesson(self, c, low, q):
        m = re.match(r"^(?:show|open|give|print|hand out|hand|pull up|find|get|see|send|share|bring up|what's|where's|where is|is there|do we have|read)?\s*(?:me |him |her |them |\{name\} |us )*(?:the |a |an |any |his |her |their )?"
                     r"lessons?(?: plans?| pdfs?| pages?)?\s*(?:on|for|about|of|covering|to|from)?\s*(.*)$", low)
        x = m.group(1).strip() if m else ""
        if not m:
            m = re.match(r"^(?:show|open|give|print|hand out|pull up|find|get|see|send|share)\s+(?:me |him |her |them |\{name\} |us )*(?:the |a |an )?(.+?)\s+lessons?(?: pdfs?)?(?: (?:to|for) \{name\})?$", low)
            x = m.group(1).strip() if m else ""
        if not m:
            return False
        x = re.sub(r"^(?:\{name\}|him|her|them)\s*(?:on|about|for)?\s*", "", x).strip()
        x = re.sub(r"\s*(?:for|to) (?:\{name\}|him|her|them)$", "", x).strip()
        if not x or re.fullmatch(r"(?:next|what's next|next session|upcoming|today|today's (?:session|topics)|the next (?:session|topics?|one)|(?:his|her|their) next (?:session|topics?))", x):
            for n in self._need_student():
                self._do(op="lesson", student=n, ids=[], what="next")
            return True
        if self.who:
            n = self.who[0]
            try:
                r = self.finder(n).rank(x)
                ids = self.select(x, n) if not r or r[0][1] or re.search(r"\d", x) else self._anywhere(x)
            except Unknown:
                ids = self._anywhere(x)
        else:
            ids = self._anywhere(x)
        self._do(op="lesson", student=self.who[0] if self.who else "", ids=ids, what=x)
        return True

    def _anywhere(self, x: str) -> list[str]:
        """A topic by name on any course (no student needed)."""
        f = Finder(self.cat, {"name": "", "subject": "", "coverNextSession": []}, self.ctx.ws)
        f.map_ids = [m.id for m in self.cat.maps.values() if m.kind == "default"]
        f.pool = list(self.cat.topics)
        for m in f.map_ids:
            for u in self.cat.maps[m].units:
                for t in u["topics"]:
                    f._unit_of.setdefault(t, u["title"])
        return f.named(x, self.ctx.answers)


def _day(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d:%b} {d.day}"


def understand(ctx, data: dict | None = None, cat=None) -> list[dict]:
    data = data if data is not None else roster.load(ctx.ws)
    cat = cat if cat is not None else maps.load(ctx.ws)
    return Parser(ctx, data, cat).parse(ctx.text)
