"""Worksheets, evals and homework made and changed on this computer (tutorassist/offline/request.py, makers.py, papers.py)."""
from types import SimpleNamespace as N

import pytest

from tutorassist import maps, offline, roster
from tutorassist.offline import bank, papers, selftest
from tutorassist.offline.actions import save_undo
from tutorassist.offline.papers import Paper
from tutorassist.offline.understand import understand
from tutorassist.studio import build

from fake_ollama import FakeOllama
from test_offline import NOW, say, student, ws  # noqa: F401 — the workspace fixture

DAY = "2026-10-20"
CLAUDES = """Ana — Homework: Equations
Algebra I · October 20, 2026
[settings density: normal]

Problem 1. Solve for $x$: $3x + 5 = 20$
Problem 2. A plumber charges \\$40 plus \\$25 an hour. How long is a \\$115 job?
Problem 3. Graph it.
[graph]
x: -3 to 3
y: -3 to 3
y = x
[/graph]

Answer Key
1. $x = 5$
2. 3 hours
3. A line through the origin.
"""


@pytest.fixture()
def quick(monkeypatch):
    """Skip LaTeX: what's on the page is what these tests look at."""
    monkeypatch.setattr(build, "build_source", lambda ws, f, previews=False: N(ok=True, error="", outputs=[N(pdf=str(p.relative_to(ws))) for p in build.output_paths(ws, f)]))


def paper(ws, doc, name="Ana"):  # noqa: F811
    return Paper.load((ws / ".work" / "sources" / DAY / f"{name}_{doc}.txt").read_text(encoding="utf-8"))


def reads(ws, text, name="Ana", **kw):  # noqa: F811
    ctx = offline.Context(ws=ws, text=text, now=NOW, student=name, date=DAY, **kw)
    return understand(ctx, roster.load(ws), maps.load(ws))


def one(acts):
    got = [a for a in acts if a["op"] == "paper"]
    assert len(got) == 1, acts
    return got[0]


@pytest.mark.parametrize("text, doc, do, total, counts", [
    ("Create a 25 question homework. 5 questions on slope, 5 questions on inequalities, and then 15 of the others should be based on past content", "Homework", "make", 25, [5, 5, 15]),
    ("Create a 25 question homework for Ana. 5 questions on slope, 5 questions on inequalities, and then 15 of the others should be based on past content.", "Homework", "make", 25, [5, 5, 15]),
    ("make an evaluation that's 20 questions on the same content", "Eval", "make", 20, None),
    ("Could you create a short 6 question quiz for adding and subtracting negative integers?", "Eval", "make", 6, None),
    ("Make a homework on slope and inequalities. Keep it between 15-20 questions", "Homework", "make", 18, None),
    ("make the eval shorter", "Eval", "shorter", 0, None),
    ("reduce the homework to 20 questions", "Homework", "count", 20, None)])
def test_reads_requests(ws, quick, text, doc, do, total, counts):  # noqa: F811
    a = one(reads(ws, text))
    assert (a["doc"], a["do"]) == (doc, do)
    if total:
        assert a["total"] == total or sum(p["n"] for p in a["parts"]) == total
    if counts:
        assert [p["n"] for p in a["parts"]] == counts


def test_reads_changes_to_numbered_problems(ws, quick):  # noqa: F811
    say(ws, "make an eval with 8 questions on these topics", "Ana")
    kw = {"last_doc": "Eval"}
    assert one(reads(ws, "remove questions 4 and 6-8", **kw))["nums"] == [4, 6, 7, 8]
    a = one(reads(ws, "make the question on 4 simpler", **kw))
    assert (a["do"], a["nums"], a["level"]) == ("swap", [4], 1)
    a = one(reads(ws, "add 2 more like problem 3", **kw))
    assert (a["do"], a["like"], a["total"]) == ("add", 3, 2)
    a = one(reads(ws, "replace question 2 with one on slope", **kw))
    assert a["do"] == "swap" and a["nums"] == [2] and a["parts"]


@pytest.mark.parametrize("text", ["give me an empty graph for 2b on the guided worksheet", "compress the homework onto one page", "make the equations stick out on the worksheet", "make the font larger on the eval", "create the graph for the homework",
                                  "could you add visuals to the guided worksheet", "for questions 3-5, make it multiple parts", "question 4 on the eval is wrong", "give the quiz some more inverse stuff, like four", "why did you put this on the eval"])
def test_what_it_must_not_guess(ws, quick, text):  # noqa: F811
    assert not [a for a in reads(ws, text) if a["op"] == "paper"]


def test_partial_fractions_are_not_fractions(ws, quick):  # noqa: F811
    ps = one(reads(ws, "make homework on partial fractions"))["parts"]
    assert all(p["drill"] in ("", "partial-fractions") for p in ps)


def test_makes_real_pdfs_and_takes_them_back(ws):  # noqa: F811
    r = say(ws, "make a 6 question homework on these topics", "Ana")
    assert [f.rsplit("_", 1)[-1] for f in r.files] == ["Homework.pdf", "Answers.pdf"] and all((ws / f).stat().st_size > 5000 for f in r.files)
    p = paper(ws, "Homework")
    assert len(p.qs) == 6 and all(q.key for q in p.qs) and p.head[0].startswith("Ana — Homework")
    save_undo(ws, "a", r.undo)
    r2 = say(ws, "take out number 2 and add 3 more", "Ana", last_doc="Homework")
    assert len(paper(ws, "Homework").qs) == 8
    save_undo(ws, "b", r2.undo)
    offline.undo(ws, "b")
    assert [q.text for q in paper(ws, "Homework").qs] == [q.text for q in p.qs]
    offline.undo(ws, "a")
    assert not (ws / r.files[0]).exists() and not (ws / ".work/sources" / DAY / "Ana_Homework.txt").exists()


def test_a_guided_worksheet_keeps_the_house_format(ws, quick):  # noqa: F811
    say(ws, "make a new guided worksheet on slope", "Ana")
    t = paper(ws, "Guided").qs[0].text
    assert "[box: Key idea]" in t and "**Example A" in t and "**Now you try.**" in t and "\n(a) " in t
    assert paper(ws, "Guided").qs[0].key.startswith("(a)")


def test_problems_are_not_repeated(ws, quick):  # noqa: F811
    say(ws, "make a 6 question homework on these topics", "Ana")
    say(ws, "make an eval with 6 questions on these topics", "Ana")
    a, b = ({q.text for q in paper(ws, d).qs} for d in ("Homework", "Eval"))
    assert not a & b


def test_changes_a_document_claude_wrote(ws, quick):  # noqa: F811
    f = ws / ".work" / "sources" / DAY / "Ana_Homework.txt"
    f.write_text(CLAUDES, encoding="utf-8")
    say(ws, "remove question 1 and add 2 questions on slope", "Ana", last_doc="Homework")
    p = paper(ws, "Homework")
    assert len(p.qs) == 4 and "plumber" in p.qs[0].text and "[graph]" in p.qs[1].text and p.qs[1].key == "A line through the origin."
    assert Paper.load(p.dump()).dump() == p.dump()


def test_a_build_that_fails_changes_nothing(ws, monkeypatch):  # noqa: F811
    f = ws / ".work" / "sources" / DAY / "Ana_Homework.txt"
    f.write_text(CLAUDES, encoding="utf-8")
    monkeypatch.setattr(build, "build_source", lambda ws, f, previews=False: N(ok=False, error="boom", outputs=[]))
    r = say(ws, "remove question 1", "Ana", last_doc="Homework")
    assert f.read_text(encoding="utf-8") == CLAUDES and not r.undo and not r.files and "boom" in r.text


def test_every_topic_has_checked_problems(ws):  # noqa: F811
    cat = maps.load(ws)
    few = [t for t in maps.lesson_index(ws) if len(bank.items(cat, t)) < 2]
    assert not few
    for t in list(maps.lesson_index(ws))[::40]:
        for i in bank.items(cat, t):
            assert i.key.strip() and Paper.load(Paper(["T", "S"], [papers.Q(i.text, i.key)]).dump()).qs[0].key.strip(), i.id


def test_self_test_scores_a_model(monkeypatch):
    step = {"do": "make", "document": "", "items": [], "problems": [], "total": 0, "text": ""}

    def reply(system, user, body):
        if "one word" in system:
            return "Yes"
        if "write practice problems" in system:
            return {"problems": [{"problem": "Solve $3x + 5 = 20$.", "work": "", "answer": "$x = 5$", "check": {"kind": "solve", "given": "3x + 5 = 20", "result": "5"}}] * 2}
        ask = user.split("THE TUTOR'S MESSAGE:")[1]
        if "scrap 2 and 5" in ask:
            return {"steps": [{**step, "do": "remove", "document": "eval", "problems": [2, 5]}], "left": []}
        return {"steps": [], "left": ["I don't know"]}
    f = FakeOllama(reply)
    monkeypatch.setenv("OLLAMA_HOST", f"127.0.0.1:{f.port}")
    try:
        r = selftest.run("test:1b")
    finally:
        f.close()
    by = {x["ask"]: x["ok"] for x in r["rows"]}
    assert by["scrap 2 and 5 from that quiz"] and not by["negatives keep tripping her up"] and r["wrote"] == r["wroteOf"] == r["sure"] == 8
    assert "Another model" in selftest.verdict(r) and "scrap 2 and 5" in selftest.report(r)
