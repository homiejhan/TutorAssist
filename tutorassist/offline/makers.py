"""Carries out paper actions: makes, changes and builds a session's documents.

Works on ``papers.Paper`` objects and writes each one once at the end of the message, so
"remove question 9 and add two like 8" is one build. The old text goes into the undo record.
"""
from __future__ import annotations

import datetime as dt
import random
from collections import Counter
from pathlib import Path

from .. import calendar_ics, maps
from ..studio import build
from . import papers
from .papers import NAME, Paper, Part, Picker, Q, Seen
from .topics import Finder

HOMEWORK = 12  # questions, when there's no earlier homework to go by


class PaperWork:
    def __init__(self, ctx, cat, doer):
        self.ctx, self.cat, self.doer = ctx, cat, doer
        self.open: dict[Path, dict] = {}       # source → {"paper", "old", "student", "doc", "notes"}
        self.pickers: dict[str, Picker] = {}
        self.guided: dict[str, list[str]] = {}  # student → topics of a guided worksheet made in this message
        self.before: dict[str, str | None] = {}
        self.files: list[str] = []

    # ------------------------------------------------------------------ the session
    def day(self, a: dict) -> str:
        return a.get("date") or self.ctx.date or self.ctx.now.date().isoformat()

    def event(self, name: str, day: str) -> dict | None:
        tz = self.ctx.now.tzinfo
        evs = calendar_ics.sessions_on(calendar_ics.load_schedule(self.ctx.ws), dt.date.fromisoformat(day), tz)
        return next((e for e in evs if (e.get("student") or "").lower() == name.lower()), None)

    def minutes(self, name: str, day: str) -> int | None:
        e = self.event(name, day)
        return calendar_ics.event_minutes(e) if e else None

    def subject(self, s: dict, a: dict, topics: list[str]) -> str:
        subs = [e["subject"] for e in maps.subject_entries(s)]
        if a.get("subject"):
            return a["subject"]
        if len(subs) > 1 and topics:
            mine = [e["subject"] for e in maps.subject_entries(s)
                    if any(t in self.cat.maps[m].topic_ids() for m in maps.maps_for_subject(self.cat, e) for t in topics)]
            return " and ".join(mine or subs)
        return " and ".join(subs)

    def src(self, name: str, day: str, doc: str) -> Path:
        return self.ctx.ws / ".work" / "sources" / day / f"{name}_{doc}.txt"

    def picker(self, name: str) -> Picker:
        if name not in self.pickers:
            rng = random.Random(f"{name} {self.ctx.now.isoformat()}")
            self.pickers[name] = Picker(self.cat, Seen(self.ctx.ws, name), rng, self.ctx.writer)
        return self.pickers[name]

    def finder(self, s: dict, subject: str | None = None) -> Finder:
        return Finder(self.cat, s, self.ctx.ws, subject)

    def get(self, name: str, day: str, doc: str) -> dict | None:
        """A paper that exists (or was made earlier in this message)."""
        f = self.src(name, day, doc)
        if f in self.open:
            return self.open[f]
        try:
            old = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        self.open[f] = {"paper": Paper.load(old), "old": old, "student": name, "doc": doc, "said": [], "dirty": False}
        return self.open[f]

    def put(self, name: str, day: str, doc: str, paper: Paper, said: str) -> None:
        f = self.src(name, day, doc)
        had = self.get(name, day, doc)
        self.open[f] = {"paper": paper, "old": had["old"] if had else None, "student": name, "doc": doc, "said": [said], "dirty": True}

    def session_topics(self, s: dict, day: str, subject: str | None = None) -> list[str]:
        name = s["name"]
        if self.guided.get(name):
            return self.guided[name]
        f = self.finder(s, subject)
        sh = f.sheet(day)
        if sh and sh.ids:
            return sh.ids
        ev = self.event(name, day)
        n = papers.topics_for(self.minutes(name, day))
        subs = [e["subject"] for e in maps.subject_entries(s)]
        teach = [x for x in subs if not ev or not ev.get("subjects") or x in ev["subjects"]] if not subject and len(subs) > 1 else [subject]
        lists = [(g.queue + [t for t in g.upcoming(n) if t not in g.queue])[:n] for g in (self.finder(s, x) for x in teach)]
        out: list[str] = []
        for i in range(n):  # subjects taught together take turns
            for li in lists:
                if i < len(li) and len(out) < max(n, len(lists)) and li[i] not in out:
                    out.append(li[i])
        return out

    # ------------------------------------------------------------------ one action
    def do(self, a: dict) -> None:
        s = self.doer.student(a["student"])
        day = self.day(a)
        if a["do"] != "make" and not self.get(s["name"], day, a["doc"]):
            if a["do"] == "add" and a["doc"] != "Guided" or a["do"] == "equations":
                a = {**a, "do": "make", **({"first": "equations"} if a["do"] == "equations" else {})}
            else:
                self.doer.out.append(f"There's no {NAME[a['doc']]} for {s['name']} {self.doer.phrase(day)} to change.")
                return
        getattr(self, "do_" + a["do"])(a, s, day)

    def _parts(self, a: dict, s: dict, day: str) -> list[Part]:
        out = []
        for p in a.get("parts") or []:
            ts = p["topics"]
            if p.get("label") == "today's topics" and self.guided.get(s["name"]):
                ts = self.guided[s["name"]]
            if not ts and not p.get("drill"):
                ts = [t for q in a["parts"] for t in q["topics"]] or self.session_topics(s, day, a.get("subject"))
            out.append(Part(list(ts), p.get("drill", ""), p.get("n", 0), p.get("level") or a.get("level") or 0, p.get("word") or bool(a.get("word")), p.get("label", ""), p.get("style", "")))
        no = {t for p in a.get("avoid") or [] for t in p["topics"]}
        nod = {p["drill"] for p in a.get("avoid") or [] if p.get("drill")}
        for p in out:
            p.topics = [t for t in p.topics if t not in no]
        return [p for p in out if p.topics or p.drill and p.drill not in nod or p.style]

    def _mix(self, paper: Paper, topics: list[str]) -> list[Part]:
        """What a paper is made of, as parts with counts."""
        c: Counter = Counter()
        parts: dict[tuple, Part] = {}
        for q in paper.qs:
            p = papers.like(self.cat, q, topics)
            if p:
                k = (p.drill, tuple(p.topics))
                parts.setdefault(k, p)
                c[k] += 1
        for k, p in parts.items():
            p.n = c[k]
        return list(parts.values())

    def _around(self, s: dict, day: str, a: dict) -> list[str]:
        """Topics a problem on this student's pages could be about."""
        f = self.finder(s, a.get("subject"))
        near = self.session_topics(s, day, a.get("subject"))
        return list(dict.fromkeys([*near, *f.queue, *[t for t in f.pool if t in f.covered][-60:]]))

    def _scale(self, parts: list[Part], total: int) -> list[Part]:
        have = sum(p.n for p in parts) or 1
        raw = [p.n * total / have for p in parts]
        ns = [int(x) for x in raw]
        for i in sorted(range(len(raw)), key=lambda i: ns[i] - raw[i])[: total - sum(ns)]:
            ns[i] += 1
        for p, n in zip(parts, ns):
            p.n = n
        return [p for p in parts if p.n]

    def _usual(self, name: str, doc: str, day: str) -> int:
        """About as long as this student's last few."""
        ns = []
        for f in sorted((self.ctx.ws / ".work" / "sources").glob(f"*/{name}_{doc}.txt"), reverse=True):
            if f.parent.name < day and len(ns) < 3:
                try:
                    ns.append(len(Paper.load(f.read_text(encoding="utf-8")).qs))
                except (OSError, UnicodeDecodeError, ValueError):
                    continue
        return max(8, min(40, round(sum(ns) / len(ns)))) if ns else HOMEWORK

    def do_make(self, a: dict, s: dict, day: str) -> None:
        name, doc = s["name"], a["doc"]
        pick = self.picker(name)
        parts = self._parts(a, s, day)
        old = self.get(name, day, doc)
        base = None
        if a.get("like"):
            base = None if a.get("when") == "last" else self.get(name, day, a["like"])
            if not base:
                prev = sorted((p.parent.name for p in (self.ctx.ws / ".work" / "sources").glob(f"*/{name}_{a['like']}.txt") if p.parent.name < day), reverse=True)
                base = self.get(name, prev[0], a["like"]) if prev else None
            if not base:
                self.doer.out.append(f"I couldn't find an earlier {NAME[a['like']]} for {name} to go by, so this uses the session's topics.")
        elif not parts and a.get("fresh") and old and doc != "Guided":
            base = old
        if doc == "Guided":
            return self._make_guided(a, s, day, parts, base, pick)
        total = a.get("total") or 0
        if base:
            mix = self._mix(base["paper"], self._around(s, day, a)) if base["doc"] != "Guided" else [Part(self.session_topics(s, day))]
            size = len(base["paper"].qs) if base["doc"] != "Guided" else self._usual(name, doc, day)
            given = sum(p.n for p in parts)
            want = max(1, (total or round(size * a.get("scale", 1)) + given) - given)
            for p in mix:
                p.level = a.get("level") or p.level
                p.n = p.n or want
            parts = self._scale(mix, want) + parts
            total = want + given
        if not parts:
            parts = [Part(self.session_topics(s, day, a.get("subject")), level=a.get("level") or 0, word=bool(a.get("word")))]
        if not total:
            fixed = sum(p.n for p in parts)
            free = [p for p in parts if not p.n]
            usual = papers.count_for(self.minutes(name, day)) if doc == "Eval" else self._usual(name, doc, day)
            total = fixed + (max(len(free) * 2, usual - fixed) if free else 0)
        total = min(total, 120)
        if a.get("scale") and not base:
            total = max(1, round(total * a["scale"]))
        given = sum(p.n for p in parts)
        if given >= total:  # the counts add up already
            parts = [p for p in parts if p.n] or parts
        if given and given < total and all(p.n for p in parts):  # "38 relevant questions" of 70: the rest is review or today's work
            rest = self.session_topics(s, day, a.get("subject"))
            parts.append(Part(rest, n=total - given, level=a.get("level") or 0, label="today's topics"))
        qs = papers.problems(parts, total, pick)
        if not qs:
            self.doer.out.append(f"I have no problems on that for {name}'s {NAME[doc]}.")
            return
        topics = list(dict.fromkeys(q.topic for q in qs if q.topic))
        if a.get("examples"):
            self._with_examples(qs)
        named = [t for p in parts for t in p.topics if t in topics] or topics
        paper = Paper(papers.head(self.cat, doc, s, day, named, self.subject(s, a, named), parts[0].label if not named else ""), qs)
        if a.get("first") == "equations":
            self._equations_first(paper, named)
        self.put(name, day, doc, paper, self._told(f"**{NAME[doc].capitalize()} for {name}**", qs, parts, pick))

    def _make_guided(self, a: dict, s: dict, day: str, parts: list[Part], base, pick: Picker) -> None:
        name = s["name"]
        mins = self.minutes(name, day)
        f = self.finder(s, a.get("subject"))
        if parts:
            cap = 6 if any(p.label == "past topics" for p in parts) else 9
            topics = list(dict.fromkeys(t for p in parts for t in (p.topics or [x for x in papers.drills.BY_ID[p.drill].topics][:1])))[:cap]
        elif a.get("fresh") and (sh := f.sheet(day)) and sh.ids:
            topics = sh.ids
        else:
            self.guided.pop(name, None)
            n = papers.topics_for(mins)
            topics = self.session_topics(s, day, a.get("subject"))
            if (sh := f.sheet(day)) and set(sh.ids) <= f.covered:  # that one is done: what's next
                topics = (f.queue + [t for t in f.upcoming(n) if t not in f.queue])[:n]
        topics = [t for t in topics if t in self.cat.topics]
        if not topics:
            self.doer.out.append(f"There's nothing left on {name}'s map to teach. Tell me a topic.")
            return
        n = -(-a["total"] // len(topics)) if a.get("total") else 3
        paper = papers.guided(self.cat, s, day, topics, self.subject(s, a, topics), pick, minutes=mins, first=a.get("first", ""),
                              level=a.get("level") or 0, practice=max(2, min(8, n)))
        self.guided[name] = topics
        rows = "\n".join(f"{i}. {self.doer.topic(t)}" for i, t in enumerate(topics, 1))
        self.put(name, day, "Guided", paper, f"**Guided worksheet for {name}**{a.get('when_at', '')}\n{rows}" + ("\n\nThe equations come first." if a.get("first") else ""))

    def _with_examples(self, qs: list[Q]) -> None:
        """A worked example before each topic's problems."""
        done = set()
        for q in qs:
            if q.topic and q.topic not in done and not q.layout:
                done.add(q.topic)
                le = papers.bank.lesson(self.cat, q.topic)
                if le and le.examples:
                    body = papers.re.sub(r"^\*\*Example [A-Z](?: \((.*?)\))?\.?\*\*", "**Example.**", le.examples[0][0])
                    q.text = f"[box: Worked example: {papers.title_of(self.cat, q.topic)}]\n{body}\n[/box]\n\n{q.text}"
                    q.text = "\n" + q.text

    def _equations_first(self, paper: Paper, topics: list[str]) -> bool:
        q = papers.formulas(self.cat, topics)
        if not q:
            return False
        first = paper.qs[0]
        if first.layout:
            paper.qs.insert(0, q)
        else:
            first.text = "\n" + q.text.split("\n\n", 1)[1] + "\n\n" + first.text
        return True

    def _told(self, title: str, qs: list[Q], parts: list[Part], pick: Picker) -> str:
        rows = []
        for p in parts:
            n = sum(1 for q in qs if (q.src == f"drill:{p.drill}" if p.drill else q.topic in p.topics and not (q.src.startswith("drill:") and any(x.drill and q.src == f"drill:{x.drill}" for x in parts))))
            what = p.label or (papers.title_of(self.cat, p.topics[0]) if len(p.topics) == 1 else "")
            if len(parts) == 1 and len(p.topics) > 1:
                c = Counter(q.topic for q in qs)
                rows += [f"- {papers.title_of(self.cat, t)}: {c[t]}" for t in p.topics if c[t]][:8]
            elif n and what:
                hard = papers.LEVEL.get(p.level, "")
                rows.append(f"- {what[:1].upper() + what[1:]}: {p.n or n}" + (f" ({hard})" if hard else "") + (" (word problems)" if p.word else ""))
        return f"{title}: {len(qs)} questions\n" + "\n".join(dict.fromkeys(rows))

    # ------------------------------------------------------------------ changes to a paper that's there
    def _edit(self, a: dict, s: dict, day: str) -> tuple[dict, list[Q]]:
        o = self.get(s["name"], day, a["doc"])
        o["dirty"] = True
        return o, o["paper"].qs

    def _nums(self, nums: list[int], qs: list[Q]) -> list[int]:
        return sorted({n - 1 if n > 0 else len(qs) + n for n in nums if 0 < n <= len(qs) or -len(qs) <= n < 0})

    def do_remove(self, a: dict, s: dict, day: str) -> None:
        o, qs = self._edit(a, s, day)
        if a.get("avoid"):
            no = {t for p in a["avoid"] for t in p["topics"]}
            nod = {p["drill"] for p in a["avoid"] if p.get("drill")}
            around = list(dict.fromkeys([*no, *self._around(s, day, a)]))
            gone = []
            for i, q in enumerate(qs):
                p = papers.like(self.cat, q, around)
                if p and (set(p.topics) & no or p.drill in nod):
                    gone.append(i)
            if not gone:
                o["dirty"] = bool(o["said"])
                self.doer.out.append(f"I didn't see questions about that on the {NAME[a['doc']]}, so I left it as it is.")
                return
        else:
            gone = self._nums(a["nums"], qs)
        if not gone or len(gone) == len(qs):
            o["dirty"] = bool(o["said"])
            self.doer.out.append(f"The {NAME[a['doc']]} has {len(qs)} questions, so I left it as it is.")
            return
        o["paper"].qs = [q for i, q in enumerate(qs) if i not in gone]
        o["said"].append(f"Took out {_list([i + 1 for i in gone])}.")

    def do_add(self, a: dict, s: dict, day: str) -> None:
        o, qs = self._edit(a, s, day)
        pick = self.picker(s["name"])
        if a["doc"] == "Guided":
            topics = [t for p in self._parts(a, s, day) for t in (p.topics or papers.drills.BY_ID[p.drill].topics[:1])]
            sh = self.finder(s).sheet(day)
            topics = [t for t in dict.fromkeys(topics) if not sh or t not in sh.ids][:6]
            book = (s.get("textbook") or "").split()
            for t in topics:
                q = papers.guided_block(self.cat, t, book[0] if book else None, pick, level=a.get("level") or 0)
                if q:
                    qs.append(q)
                    o["said"].append(f"Added {self.doer.topic(t)}.")
            if not topics:
                self.doer.out.append("Those topics are on the guided worksheet already.")
            return
        if a.get("like"):
            k = self._nums([a["like"]], qs)
            p = papers.like(self.cat, qs[k[0]], self._around(s, day, a)) if k else None
            if not p:
                self.doer.out.append(f"I couldn't tell what problem {a['like']} practices.")
                o["dirty"] = bool(o["said"])
                return
            p.n = a.get("total") or 1
            parts = [p]
        else:
            parts = self._parts(a, s, day)
            if not parts:
                parts = self._mix(o["paper"], self._around(s, day, a)) or [Part(self.session_topics(s, day))]
                parts = self._scale([Part(p.topics, p.drill, p.n or 1, a.get("level") or 0, bool(a.get("word")), p.label) for p in parts], a.get("total") or max(3, len(qs) // 3))
        total = a.get("total") or sum(p.n for p in parts) or 2 * len(parts)
        new = papers.problems(parts, total, pick)
        n0 = len(qs)
        qs += new
        o["said"].append(f"Added {_list(list(range(n0 + 1, len(qs) + 1)))}" + (f" on {_labels(self.cat, parts)}" if _labels(self.cat, parts) else "") + "." if new else "I had nothing new to add.")

    def do_swap(self, a: dict, s: dict, day: str) -> None:
        o, qs = self._edit(a, s, day)
        pick = self.picker(s["name"])
        at = self._nums(a["nums"], qs)
        extra = [n for n in a["nums"] if n == len(qs) + 1] if a.get("like") else []  # "make a question 10 just like 9" when there are 9
        if not at and not extra:
            self.doer.out.append(f"The {NAME[a['doc']]} has {len(qs)} questions, so I left it as it is.")
            o["dirty"] = bool(o["said"])
            return
        around = self._around(s, day, a)
        parts = self._parts(a, s, day)
        if parts:
            total = max(a.get("total") or 0, len(at)) or len(at)
            new = papers.problems(parts, total, pick)
            keep = [q for i, q in enumerate(qs) if i not in at]
            o["paper"].qs = keep[: at[0]] + new + keep[at[0]:]
            o["said"].append(f"Replaced {_list([i + 1 for i in at])} with {len(new)} on {_labels(self.cat, parts)}.")
            return
        done, stuck = [], []
        for i in [*at, *([len(qs)] if extra else [])]:
            model = qs[self._nums([a["like"]], qs)[0]] if a.get("like") and self._nums([a["like"]], qs) else qs[i] if i < len(qs) else None
            p = papers.like(self.cat, model, around) if model else None
            if p:
                p.level = a.get("level") or 0
                new = pick.take(p, 1)
            if not p or not new:
                stuck.append(i + 1)
                continue
            new[0].layout = model.layout if new[0].layout else ""
            qs[i: i + 1] = new
            done.append(i + 1)
        if done:
            o["said"].append(f"New {'problem' if len(done) == 1 else 'problems'} {_list(done)}" + (f", {papers.LEVEL[a['level']]}" if a.get("level") in papers.LEVEL else "") + ".")
        if stuck:
            self.doer.out.append(f"I couldn't tell what {_list(stuck)} practices, so I left it.")
            o["dirty"] = bool(o["said"])

    def do_count(self, a: dict, s: dict, day: str) -> None:
        o, qs = self._edit(a, s, day)
        n = max(1, min(a["total"], 120))
        around = self._around(s, day, a)
        if n == len(qs):
            self.doer.out.append(f"The {NAME[a['doc']]} already has {n} questions.")
            o["dirty"] = bool(o["said"])
            return
        if a["doc"] == "Guided":
            self.doer.out.append("A guided worksheet has one numbered block per topic. Tell me a topic to add or a problem to take out.")
            o["dirty"] = bool(o["said"])
            return
        was = len(qs)
        if a.get("scope") == "start" and qs[0].layout:  # just the quick ones at the top
            top = next((i for i, q in enumerate(qs) if not q.layout), len(qs))
            if n < top:
                del qs[n:top]
                o["said"].append(f"Now {n} quick ones at the start (was {top}), {len(qs)} questions in all.")
                return
        if n < len(qs):
            keys = [(p.drill, tuple(p.topics)) if (p := papers.like(self.cat, q, around)) else None for q in qs]
            while len(qs) > n:  # thin out whatever there's most of, from its end
                k = Counter(keys).most_common(1)[0][0]
                i = len(keys) - 1 - keys[::-1].index(k)
                del qs[i], keys[i]
        else:
            mix = self._mix(o["paper"], around) or [Part(self.session_topics(s, day), n=1)]
            qs += papers.problems(self._scale(mix, n - was), n - was, self.picker(s["name"]))
        o["said"].append(f"Now {len(qs)} questions (was {was}).")

    def do_level(self, a, s, day):
        """Every problem again, easier or harder."""
        o, qs = self._edit(a, s, day)
        if a["doc"] == "Guided":
            return self.do_make({**a, "do": "make", "fresh": True}, s, day)
        n = len(o["said"])
        self.do_swap({**a, "nums": list(range(1, len(qs) + 1))}, s, day)
        if len(o["said"]) > n:
            o["said"][-1] = f"{papers.LEVEL[a['level']].capitalize()} problems throughout, on the same topics."

    def do_shorter(self, a, s, day):
        n = len(self._edit(a, s, day)[1])
        self.do_count({**a, "total": max(1, min(n - 1, round(n * .7)))}, s, day)

    def do_longer(self, a, s, day):
        n = len(self._edit(a, s, day)[1])
        self.do_count({**a, "total": max(n + 1, round(n * 1.35))}, s, day)

    def do_equations(self, a: dict, s: dict, day: str) -> None:
        o, qs = self._edit(a, s, day)
        topics = self.session_topics(s, day, a.get("subject"))
        q = papers.formulas(self.cat, topics)
        if not q:
            self.doer.out.append("These topics' lessons have no equations to list.")
            o["dirty"] = bool(o["said"])
            return
        if a["doc"] == "Guided":
            if "Equations for this section" in qs[0].text:
                qs.pop(0)
            qs.insert(0, q)
        else:
            self._equations_first(o["paper"], topics)
        o["said"].append("The equations for these topics come first now.")

    # ------------------------------------------------------------------ writing
    def flush(self) -> bool:
        """Write and build what changed. True when anything did."""
        any_ = False
        for f, o in self.open.items():
            if not o["dirty"]:
                continue
            if self.ctx.stopped():
                break
            what = f"{o['student']}'s {NAME[o['doc']]}"
            self.ctx.say(f"Building {what}…")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(o["paper"].dump(), encoding="utf-8")
            r = build.build_source(self.ctx.ws, f)
            if not r.ok and any(q.src.startswith("model") for q in o["paper"].qs):  # a written problem LaTeX won't take
                n = len(o["paper"].qs)
                o["paper"].qs = [q for q in o["paper"].qs if not q.src.startswith("model")]
                if o["paper"].qs:
                    f.write_text(o["paper"].dump(), encoding="utf-8")
                    r = build.build_source(self.ctx.ws, f)
                    o["said"].append(f"I left out {n - len(o['paper'].qs)} written by the local model: they wouldn't build.")
            if not r.ok:
                if o["old"] is None:
                    f.unlink(missing_ok=True)
                else:
                    f.write_text(o["old"], encoding="utf-8")
                    build.build_source(self.ctx.ws, f)
                self.doer.out.append(f"I couldn't build {what}, so {'it is as it was' if o['old'] is not None else 'I left it out'}. ({r.error})")
                continue
            any_ = True
            self.before.setdefault(str(f.relative_to(self.ctx.ws)), o["old"])
            o["dirty"], o["old"] = False, o["paper"].dump()
            self.files += [x.pdf for x in r.outputs]
            said, o["said"] = o["said"], []
            self.doer.out.append(said[0] if len(said) == 1 and said[0].startswith("**") else f"**{NAME[o['doc']].capitalize()} for {o['student']}**\n" + "\n".join("- " + x for x in said) if not said[0].startswith("**") else said[0] + "\n" + "\n".join("- " + x for x in said[1:]))
        notes = []
        rep = sum(p.repeats for p in self.pickers.values())
        wrote = sum(p.written for p in self.pickers.values())
        loose = sum(p.unchecked for p in self.pickers.values())
        for p in self.pickers.values():
            p.repeats = p.written = p.unchecked = 0
        if any_ and rep:
            notes.append(f"{rep} {'is a problem' if rep == 1 else 'are problems'} they've seen before: I ran out of new ones on that.")
        if any_ and wrote:
            notes.append(f"The local model wrote {wrote} of these" + (", and exact math confirmed the answers." if not loose else
                         f". Exact math can't check {'that kind' if loose == wrote else f'{loose} of them'}, but solving {'it' if loose == 1 else 'them'} a second time gave the same answer{'' if loose == 1 else 's'}. Please read {'it' if loose == 1 else 'them'} over."))
        if notes:
            self.doer.out.append(" ".join(notes))
        return any_


def _list(nums: list[int]) -> str:
    """[4, 7, 8, 9] → '4 and 7–9'"""
    runs: list[list[int]] = []
    for n in nums:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    t = [f"{a}" if a == b else f"{a}–{b}" if b > a + 1 else f"{a}, {b}" for a, b in runs]
    return ", ".join(t[:-1]) + (" and " if len(t) > 1 else "") + t[-1] if t else ""


def _labels(cat, parts: list[Part]) -> str:
    names = list(dict.fromkeys(p.label or ", ".join(papers.title_of(cat, t) for t in p.topics[:2]) for p in parts))
    return ", ".join(n for n in names[:4] if n)
