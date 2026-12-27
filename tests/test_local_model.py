"""The local model (tutorassist/offline/model.py, local.py), with a fake Ollama: what it says is checked before it's used."""
import json

import pytest

from tutorassist import offline, roster
from tutorassist.offline import local, model
from tutorassist.offline.mathcheck import verify
from tutorassist.offline.papers import Paper

from fake_ollama import FakeOllama
from test_offline import NOW, say, student, ws  # noqa: F401 — the workspace fixture

STEP = {"do": "make", "document": "", "items": [], "problems": [], "total": 0, "text": ""}


@pytest.fixture()
def fake(monkeypatch):
    made = []

    def start(reply, **kw):
        f = FakeOllama(reply, **kw)
        monkeypatch.setenv("OLLAMA_HOST", f"127.0.0.1:{f.port}")
        made.append(f)
        return f

    yield start
    for f in made:
        f.close()


def ask(ws, text, name="test:1b", **kw):
    return say(ws, text, "Ana", model=lambda: model.connect(name), **kw)


def paper(ws, doc, day="2026-10-20", name="Ana"):
    return Paper.load((ws / ".work" / "sources" / day / f"{name}_{doc}.txt").read_text(encoding="utf-8"))


def test_only_this_computer(monkeypatch):
    for raw, want in (("", "http://127.0.0.1:11434"), ("0.0.0.0:9999", "http://127.0.0.1:9999"), ("http://example.com:80", "http://127.0.0.1:80"), ("localhost", "http://localhost:11434")):
        monkeypatch.setenv("OLLAMA_HOST", raw)
        assert model.base() == want


@pytest.mark.parametrize("raw", [r'{"a": "$\frac{1}{2} \times \theta \neq \beta$", "b": 1}', r'```json' + "\n" + r'{"a": "$\\frac{1}{2} \\times \\theta \\neq \\beta$", "b": 1}' + "\n```",
                                 r'<think>{hm}</think> Sure: {"a": "$\frac{1}{2} \times \theta \neq \beta$", "b": 1,}'])
def test_json_with_latex(raw):
    got = model.loads(raw)
    assert got == {"a": r"$\frac{1}{2} \times \theta \neq \beta$", "b": 1}


def test_reads_what_the_rules_cannot(ws, fake):
    f = fake(lambda s, u, b: {"steps": [{**STEP, "document": "homework", "total": 6, "items": [
        {"topic": "A1.2.1", "count": 4, "level": "harder", "style": ""}, {"topic": "two-step", "count": 2, "level": "", "style": ""}]}], "left": []})
    r = ask(ws, "whip up something meaty for tonight, mostly multi-step stuff with a couple of warmups")
    assert "Homework for Ana**: 6 questions" in r.text and "local model read" in r.text and not r.needs_claude
    assert len(paper(ws, "Homework").qs) == 6
    sent = f.asked[0]
    assert sent["format"]["required"] == ["steps", "left"] and "A1.2.1" in sent["messages"][1]["content"] and sent["think"] is False


def test_record_changes_wait_for_a_yes(ws, fake):
    fake(lambda s, u, b: {"steps": [{**STEP, "do": "weakness", "text": "loses track of negative signs"}, {**STEP, "do": "cover", "items": [{"topic": "A1.2.1", "count": 0, "level": "", "style": ""}]}], "left": []})
    before = student(ws, "Ana")
    r = ask(ws, "negatives keep tripping her up, though the multi-step stuff has clicked by now I'd say")
    assert student(ws, "Ana") == before and r.choices == ["Yes", "No"]
    assert "negative signs" in r.text and "Solving Multi-Step Equations" in r.text
    no = offline.handle(offline.Context(ws=ws, text="No", now=NOW, pending=json.loads(json.dumps(r.pending))))
    assert student(ws, "Ana") == before and "nothing changed" in no.text.lower()
    offline.handle(offline.Context(ws=ws, text="yes", now=NOW, pending=json.loads(json.dumps(r.pending))))
    after = student(ws, "Ana")
    assert "Loses track of negative signs" in after["weaknesses"] and "A1.2.1" in after["covered"]


def test_what_is_not_there_is_dropped(ws, fake):
    fake(lambda s, u, b: {"steps": [{**STEP, "document": "eval", "items": [{"topic": "ZZ.9.9", "count": 4, "level": "", "style": ""}]},
                                    {**STEP, "do": "remove", "document": "guided", "problems": [44]}, "junk"], "left": ["draw a dragon"]})
    r = ask(ws, "zorp the quiz questions and draw a dragon")
    assert r.needs_claude and not r.files and "ZZ.9.9" in r.text and "draw a dragon" in r.text


def test_no_model_no_change(ws, monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "127.0.0.1:9")
    monkeypatch.setattr(model, "program", lambda: None)
    r = ask(ws, "zorp the frobnicator")
    assert r.needs_claude and not r.files


def test_bad_answers_are_not_used(ws, fake):
    fake(lambda s, u, b: "I'd be happy to help!")
    r = ask(ws, "zorp the frobnicator")
    assert r.needs_claude and "couldn't be read" in r.text and not r.files


def test_a_model_without_a_thinking_switch(ws, fake):
    fake(lambda s, u, b: {"steps": [], "left": ["zorp"]}, thinks=False)
    assert ask(ws, "zorp the frobnicator").needs_claude


GOOD = {"problem": r"Solve $3x + 5 = 20$.", "work": r"Subtract 5: $3x = 15$. Divide by 3.", "answer": "$x = 5$", "check": {"kind": "solve", "given": "3x + 5 = 20", "result": "5", "variable": "x"}}
WRONG = {"problem": r"Solve $2x + 1 = 9$.", "work": "", "answer": "$x = 5$", "check": {"kind": "solve", "given": "2x + 1 = 9", "result": "5", "variable": "x"}}
SWITCHED = {"problem": r"Solve $7x - 2 = 12$.", "work": "", "answer": "$x = 4$", "check": {"kind": "solve", "given": "2x = 8", "result": "4", "variable": "x"}}  # checks different math from the page's
WORDS = {"problem": "Tickets cost 12 dollars each, and there is a 5 dollar fee. What do 3 tickets cost?", "work": r"$3 \cdot 12 + 5$", "answer": r"41 dollars",
         "check": {"kind": "compute", "given": r"3 \cdot 12 + 5", "result": "41"}}


def test_written_problems_are_checked(ws, fake):
    def reply(s, u, b):
        if "Solve" not in s and "solve math" not in s:
            return {"problems": [GOOD, WRONG, SWITCHED, WORDS]}
        return {"work": "", "answer": "$41$" if "Tickets" in u else "$x = 2$"}
    fake(reply)
    ctx = offline.Context(ws=ws, text="", now=NOW)
    from tutorassist import maps
    w = local.Writer(ctx, maps.load(ws), lambda: model.connect("test:1b"))
    qs = w(local.Part(["A1.2.1"]), 2)
    assert [(q.text, q.src) for q in qs] == [(GOOD["problem"], "model"), (WORDS["problem"], "model?")]
    assert "**Answer:** $x = 5$" in qs[0].key


def test_a_style_the_lessons_do_not_have(ws, fake):
    def reply(s, u, b):
        if "write practice problems" in s:
            assert "about baseball" in u
            return {"problems": [{**WORDS, "problem": WORDS["problem"].replace("Tickets", "Baseball tickets")}]}
        if "solve math" in s:
            return {"work": "", "answer": "41"}
        return {"steps": [{**STEP, "document": "homework", "total": 3, "items": [{"topic": "A1.2.1", "count": 3, "level": "", "style": "about baseball"}]}], "left": []}
    fake(reply)
    r = ask(ws, "zorp her some baseball flavored ones for tonight")
    qs = paper(ws, "Homework").qs
    assert len(qs) == 3 and sum("Baseball" in q.text for q in qs) == 1 and "local model wrote 1" in r.text and "read it over" in r.text.lower()


@pytest.mark.parametrize("bad", ["Solve $x = $ and $", r"Solve $\write18{x}$", "[graph]\nx", "Answer Key\n1. 2", r"See $\frac{1}{2$", r"\input{x}", "```x```"])
def test_unsafe_text_is_refused(ws, bad):
    assert local.clean(bad, ws) is None


def test_clean_keeps_good_text(ws):
    assert local.clean("1. A shirt is 20% off \\(x\\).", ws) == "A shirt is 20\\% off $x$."


@pytest.mark.parametrize("args, want", [
    (("solve", "x^2 - 5x + 6 = 0", "2, 3"), True), (("solve", "x^2 - 5x + 6 = 0", "2"), False), (("solve", "|x| = -1", "\\text{no solution}"), True), (("solve", "x^2 = 9", "x = 3 or x = -3"), True),
    (("solve", "\\sin x = 0", "0"), None), (("inequality", "2x + 1 < 7", "x < 3"), True), (("inequality", "-2x \\le 6", "x \\le -3"), False), (("inequality", "-2x \\le 6", "[-3, \\infty)"), True),
    (("simplify", "(x+2)(x-2)", "x^2 - 4"), True), (("simplify", "\\frac{6}{8}", "\\frac{2}{3}"), False), (("derivative", "x^3 \\sin x", "3x^2 \\sin x + x^3 \\cos x"), True),
    (("integral", "2x", "x^2 + C"), True), (("integral", "2x", "x^3 + C"), False), (("definite", "x^2", "9", "x", "0", "3"), True), (("limit", "\\frac{\\sin x}{x}", "1", "x", "0"), True),
    (("compute", "3 \\cdot 12 + 5", "41"), True), (("compute", "3 \\cdot 12 + 5", "42"), False), (("none", "", ""), None), (("solve", "what", "5"), None)])
def test_verify(args, want):
    assert verify(*args) is want


def test_a_note_is_marked_as_unchecked(ws, fake):
    fake(lambda s, u, b: "Ana worked hard today." if "Write what they ask" in s else {"steps": [{**STEP, "do": "write", "text": "a short note to her parents"}], "left": []})
    r = ask(ws, "write a note to her parents")
    assert "Ana worked hard today." in r.text and "check it before you use it" in r.text and not r.needs_claude


def test_photo_answers_are_confirmed_first(ws, fake):
    say(ws, "make an eval with 3 questions on these topics", "Ana")
    n = len(paper(ws, "Eval").qs)
    f = fake(lambda s, u, b: {"answers": [{"number": i, "answer": "99999"} for i in range(1, n + 1)]}, vision=True)
    (ws / ".work" / "inbox").mkdir(parents=True, exist_ok=True)
    (ws / ".work" / "inbox" / "a.png").write_bytes(b"\x89PNG fake")
    before = student(ws, "Ana")
    r = ask(ws, "", kind="feedback", attachments=True, pictures=[".work/inbox/a.png"])
    assert "99999" in r.text and r.choices[0].startswith("Yes") and student(ws, "Ana") == before
    assert f.asked[0]["messages"][1]["images"]
    r = offline.handle(offline.Context(ws=ws, text=r.choices[0], now=NOW, pending=json.loads(json.dumps(r.pending))))
    while r.pending:
        r = offline.handle(offline.Context(ws=ws, text="none", now=NOW, pending=r.pending) if r.pending.get("numbered") else offline.Context(ws=ws, text="Wrong", now=NOW, pending=r.pending))
    assert f"0 of {n} right" in r.text and roster.load(ws)["students"][0]["weaknesses"]


def test_stop_keeps_things_as_they_were(ws, fake):
    fake(lambda s, u, b: {"steps": [{**STEP, "do": "make", "document": "homework"}], "left": []})
    r = say(ws, "zorp the frobnicator", "Ana", model=lambda: model.connect("test:1b", stopped=lambda: True), stopped=lambda: True)
    assert r.stopped and not r.files and not r.undo


def test_download_and_status(fake, monkeypatch):
    fake(lambda *a: "", models=[])
    got = []
    model.download.begin("new:1b", got.append)
    for _ in range(100):
        if model.download.state != "running":
            break
        import time
        time.sleep(.05)
    assert model.download.public() | {"error": ""} == {"name": "new:1b", "done": 100, "total": 100, "error": "", "state": "done"} and got == ["new:1b"]
    st = model.status("new:1b")
    assert st["running"] and st["ready"] and sum(o["suggested"] for o in st["offers"]) == 1
    assert [model.suggested(g) for g in (8, 16, 24, 32, 64)] == [model.OFFERS[0][0], model.OFFERS[1][0], model.OFFERS[1][0], model.OFFERS[2][0], model.OFFERS[2][0]]


@pytest.mark.parametrize("text, ans, want", [
    (r"Factor the trinomial, or say that it is not factorable. $x^2 + 14x + 48$", "$(x + 6)(x + 8)$", True), (r"Factor $z^2 + 5z - 24$.", "$(z + 3)(z - 8)$", False), (r"Factor $z^2 + 5z - 24$.", "$z^2 + 5z - 24$", None),
    (r"Subtract. $\frac{7}{10} - \frac{3}{10}$ Write it in simplest form.", r"$\frac{2}{5}$", True), (r"Subtract. $\frac{7}{10} - \frac{3}{10}$ Write it in simplest form.", r"$\frac{4}{10}$", None),
    (r"Solve the equation. $4x - 7 + 2x = 21$", r"$x = \frac{14}{3}$", True), (r"Solve $x^2 = 9$.", "$x = 3$", False), (r"Solve $2x + 1 < 7$.", "$x < 3$", True),
    (r"Find the inverse of $f(x) = x^2$ for $x \ge 0$.", r"$f^{-1}(x) = \sqrt{x}$", True), (r"Find the inverse of $f(x) = x^2$ for $x \ge 0$.", r"$f^{-1}(x) = -\sqrt{x}$", False),
    (r"Find the inverse of $f(x) = e^{x - 1}$.", r"$f^{-1}(x) = \ln x + 1$", True),
    (r"Let $f(x) = x^2 + 4x + 4$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = \sqrt{x} - 2$", False), (r"Let $f(x) = x^2 + 4x + 4$ for $x \ge -2$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = \sqrt{x} - 2$", True),
    (r"Let $f(x) = \frac{x}{x - 2}$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = \frac{2x}{x - 1}$", True), (r"Let $f(x) = x^3 + 1$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = \sqrt[3]{x - 1}$", True),
    (r"Let $f(x) = \sqrt{x + 4}$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = x^2 - 4$", True), (r"Let $f(x) = \ln(x - 3)$. Find $f^{-1}(x)$.", r"$f^{-1}(x) = e^x + 3$", True), (r"Differentiate $f(x) = x^3 + 2x$.", r"$f'(x) = 3x^2 + 2$", True), (r"Tickets cost \$12 each. What do 3 cost?", r"\$36", None)])
def test_answers_are_proved_from_the_page(text, ans, want):
    assert local.prove(text, ans) is want


def test_a_muddled_check_does_not_sink_a_right_answer(ws, fake):  # noqa: F811
    """What a real model did: the factored form as "given", and a subtraction called "solve"."""
    f = fake(lambda s, u, b: {})
    m = model.connect("test:1b")
    for p, a, c in ((r"Factor $x^2 + 14x + 48$.", "$(x + 6)(x + 8)$", {"kind": "simplify", "given": "(x + 6)(x + 8)", "result": "x^2 + 14x + 48"}),
                    (r"Subtract $\frac{7}{10} - \frac{3}{10}$.", r"\frac{2}{5}", {"kind": "solve", "given": r"\frac{7}{10} - \frac{3}{10}", "result": r"\frac{2}{5}"})):
        assert local.check({"problem": p, "work": "", "answer": a, "check": c}, ws, m).src == "model"
    assert not f.asked  # proved here, with no second solve


def test_steps_nobody_asked_for_are_dropped(ws, fake):  # noqa: F811
    """Small models pad: a remark became two new documents, notes and a homework setting."""
    every = [{"topic": "A1.2.1", "count": 1}]
    fake(lambda s, u, b: {"steps": [{"do": "make", "document": "guided", "items": every}, {"do": "make", "document": "eval", "items": every, "total": 6}, {"do": "homework_on"},
                                    {"do": "strength", "text": "progressing well with the current topics"}, {"do": "write", "text": "Long day."}], "left": []})
    before = student(ws, "Ana")
    r = ask(ws, "long day, glad that one went well")
    assert not r.files and not r.choices and student(ws, "Ana") == before
    r = ask(ws, "could you draw a picture of a dog at the top of the eval")
    assert not r.files and not r.choices and r.needs_claude


def test_trouble_is_never_filed_as_a_strength(ws, fake):  # noqa: F811
    fake(lambda s, u, b: {"steps": [{"do": "strength", "text": "Negatives keep tripping her up."}], "left": []})
    r = ask(ws, "negatives keep tripping her up")
    assert r.pending["actions"][0]["field"] == "weaknesses"


def test_the_prompt_stays_short(ws, fake):  # noqa: F811
    f = fake(lambda s, u, b: {"steps": [], "left": ["x"]})
    ask(ws, "zorp the frobnicator with slope")
    assert sum(len(m["content"]) for m in f.asked[0]["messages"]) < 9000


def test_a_model_that_is_too_slow_is_cut_off(ws, fake):  # noqa: F811
    import time
    fake(lambda s, u, b: "x" * 400)
    m = model.connect("test:1b")
    m.deadline = time.monotonic() - 1
    with pytest.raises(model.ModelError, match="too long"):
        m.chat("s", "u")


@pytest.mark.parametrize("told, ans, right", [  # what a real model did with "ANSWER:" in its examples
    (r"$f(x) = 2x + 3$. Find $f^{-1}(x)$ and verify that $f(f^{-1}(x)) = x$. ANSWER: $f^{-1}(x) = \frac{x - 3}{2}$", r"$f^{-1}(x) = \frac{x - 3}{2}$", True),
    (r"$f(x) = e^x$. Find $f^{-1}(x)$ and verify that $f(f^{-1}(x)) = x$. ANSWER: $f^{-1}(x) = \ln(x)$", r"$f^{-1}(x) = \ln(x)$", True),
    (r"$f(x) = \frac{2x + 1}{x - 1}$. Find $f^{-1}(x)$. ANSWER: $f^{-1}(x) = \frac{x + 1}{2 - x}$", r"$f^{-1}(x) = \frac{x + 1}{x - 2}$", True),
    (r"$f(x) = x^2 + 4x + 1$. Find $f^{-1}(x)$. ANSWER: $f^{-1}(x) = -2 + \sqrt{x - 3}$", r"$f^{-1}(x) = -2 + \sqrt{x - 3}$", False),
    (r"Solve $3x + 5 = 20$. **Answer:** $x = 5$", "$x = 5$", True), (r"Solve $3x + 5 = 20$ (answer: $5$)", "$5$", True)])
def test_the_answer_never_shows_in_the_question(ws, fake, told, ans, right):  # noqa: F811
    f = fake(lambda s, u, b: {})
    q = local.check({"problem": told, "work": "", "answer": ans, "check": {"kind": "none", "given": "", "result": ""}}, ws, model.connect("test:1b"))
    assert not f.asked and bool(q) is right
    if q:
        assert "nswer" not in q.text and "ANSWER" not in q.text and q.src == "model" and ans in q.key


def test_an_answer_told_in_passing_is_refused():
    assert local.question(r"Solve $3x + 5 = 20$ to get $x = 5$ exactly", "$x = 5$") is None
    assert local.question(r"Factor $x^2 + 5x + 6 = (x + 2)(x + 3)$.", "$(x + 2)(x + 3)$") is None
    for keep in (r"Solve $3x + 5 = 20$.", r"Tickets cost \$12 each. What do 3 tickets cost?", "Write each answer in simplest form. $\\frac{1}{2} + \\frac{1}{3}$", "How many solutions does $x^2 = 4$ have?",
                 "Write a quadratic equation with the given root: One solution is $4 - i$.", "Row-reduce and describe the solutions: $x + y = 4$, $x - y = 2$."):
        assert local.question(keep, "$41$") == keep


def test_the_examples_do_not_teach_it_to_tell(ws):  # noqa: F811
    from tutorassist import maps
    w = local.Writer(offline.Context(ws=ws, text="", now=NOW), maps.load(ws), lambda: None)
    p = w._ask(local.Part(["A1.2.1"]), "A1.2.1", 4, [])
    assert "ANSWER:" not in p and '"answer":' in p
