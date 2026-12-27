"""Marking typed answers against an answer key (tutorassist/offline/grading.py), and what follows."""
import pytest

from tutorassist import offline, roster
from tutorassist.offline import grading
from tutorassist.offline.grading import RIGHT, UNSURE, WRONG, mark, missed, read, show
from tutorassist.offline.papers import Paper

from test_offline import NOW, queued, say, student, ws  # noqa: F401 — the workspace fixture

SET = r"$x + 5 = 8$ or $x + 5 = -8$, so $x = 3$ or $x = -13$. **Answer:** $\{-13,\ 3\}$"
RANGE = r"add 1: $-3 < x < 5$. **Answer:** $(-3,\ 5)$"
OUTER = r"**Answer:** $(-\infty,\ -5] \cup [2,\ \infty)$"
FACTOR = r"$4$ and $9$. **Answer:** $(y + 4)(y + 9)$. Check: $y^2 + 13y + 36$ ✓"


@pytest.mark.parametrize("question, key, typed, want", [
    ("Solve.", SET, "3, -13", RIGHT), ("Solve.", SET, "x=-13 or x=3", RIGHT), ("Solve.", SET, "3", WRONG), ("Solve.", SET, "no solution", WRONG),
    ("Solve.", r"**Answer:** $\tfrac{14}{3}$", "4 2/3", RIGHT), ("Solve.", r"**Answer:** $\tfrac{14}{3}$", "4.67", RIGHT), ("Solve.", r"**Answer:** $\tfrac{14}{3}$", "4.6", WRONG),
    ("Solve.", "**Answer:** no solution.", "none", RIGHT), ("Solve.", "**Answer:** no solution.", "2", WRONG), ("Solve.", SET, "skipped", WRONG),
    ("Solve.", RANGE, "-3<x<5", RIGHT), ("Solve.", RANGE, "x > -3 and x < 5", RIGHT), ("Solve.", RANGE, "[-3,5]", WRONG),
    ("Solve.", OUTER, "x<=-5 or x>=2", RIGHT), ("Solve.", OUTER, "(-inf,-5] U [2,inf)", RIGHT), ("Solve.", OUTER, "x < -5 or x > 2", WRONG),
    ("Find it.", r"**Answer:** $\{(1, -1, 2)\}$", "1, -1, 2", RIGHT), ("Find it.", r"**Answer:** $(1, -1, 2)$", "(1, 2, -1)", WRONG),
    ("Points.", r"**Answer:** $\{(1, 4), (2, 6)\}$", "(1,4),(3,6)", WRONG),
    ("Factor $y^2 + 13y + 36$.", FACTOR, "(y+9)(y+4)", RIGHT), ("Factor $y^2 + 13y + 36$.", FACTOR, "y^2+13y+36", WRONG), ("Factor $y^2 + 13y + 36$.", FACTOR, "(y+4)(y+8)", WRONG),
    ("Add. Write it in simplest form.", r"$\frac{9}{15} = \frac{3}{5}$", "3/5", RIGHT), ("Add. Write it in simplest form.", r"$\frac{9}{15} = \frac{3}{5}$", "9/15", UNSURE),
    ("Find the line.", "$y = -4x$", "4x + y = 0", RIGHT), ("Find the line.", "$y = -4x$", "y = 4x", WRONG), ("Find the line.", "$25n^2 + 4$", "25n^3+4", WRONG),
    ("Find the angle.", r"**Answer:** $65°$.", "65 degrees", RIGHT), ("Find the speed.", r"$v = p/m = 455/65 = 7.0$ m/s.", "7 m/s", RIGHT), ("Find the speed.", r"$v = 455/65 = 7.0$ m/s.", "8", WRONG),
    ("How far?", r"**Answer:** $12$ ft", "4 yd", UNSURE), ("Which?", "**Answer:** B", "(b)", RIGHT), ("Which?", "**Answer:** B", "C", WRONG),
    ("Differentiate.", r"**Answer:** $f'(x) = 3x^2\cos(x^3)$", "3x^2 cos(x^3)", RIGHT), ("Differentiate.", r"**Answer:** $f'(x) = 3x^2\cos(x^3)$", "3x^2 sin(x^3)", WRONG),
    ("Integrate.", r"**Answer:** $\frac{x^3}{3} + C$", "1/3x^3+c", RIGHT), ("Integrate.", r"**Answer:** $\frac{x^3}{3} + C$", "x^3/3", UNSURE),
    ("Solve.", r"**Answer:** $x = \frac{\pi}{6}, \frac{5\pi}{6}$", "pi/6, 5pi/6", RIGHT), ("Solve.", r"**Answer:** $x = \frac{\pi}{6}, \frac{5\pi}{6}$", "30, 150", UNSURE),
    ("Solve.", r"**Answer:** $x = 2 \pm \sqrt{3}$", "2+sqrt3, 2-sqrt3", RIGHT), ("How much?", r"**Answer:** $\$1{,}200$", "$1,200", RIGHT),
    ("Is it? Name the theorem.", "Yes — Theorem 27 (opposite sides equal).", "yes", UNSURE), ("Is it? Name the theorem.", "Yes — Theorem 27.", "no", WRONG),
    ("Both.", "(a) **Answer:** $x \\le 3$\n(b) **Answer:** $x = 2$", "a) x<=3 b) 2", RIGHT), ("Both.", "(a) **Answer:** $x \\le 3$\n(b) **Answer:** $x = 2$", "a) x<=3 b) 5", WRONG),
    ("Find it.", "**Answer:** $5$", "4 (correct)", RIGHT), ("Find it.", "**Answer:** $5$", "5 ✗", WRONG), ("Find it.", "**Answer:** $5$", "f(", UNSURE)])
def test_mark(question, key, typed, want):
    assert mark(question, key, typed)[0] == want


@pytest.mark.parametrize("text, want", [
    ("missed 4 and 7", [4, 7]), ("all right except 3", [3]), ("Missed 2, 5", [2, 5]), ("All correct", []), ("perfect", []), ("he got 2, 5 and 6 wrong", [2, 5, 6]),
    ("everything correct but 1-3", [1, 2, 3]), ("got 5 out of 6", None), ("aced it", []), ("didn't miss any", []), ("1. x = 4", None)])
def test_missed(text, want):
    assert missed(text) == want


def test_reading_typed_answers():
    want = {1: "x = 4", 2: "B", 3: "(2,3)"}
    assert read("1. x = 4\n2) B\n3: (2,3)", 3) == want
    assert read("x = 4\nB\n(2,3)", 3) == want
    assert read("x = 4, B, (2,3)", 3) == want
    assert read("1) x = 4 2) B 3) (2,3)", 3) == want
    assert read("dunno", 3) is None


def test_show_uses_plain_characters():
    assert show(r"$f^{-1}(x) = -\sqrt{x + 4}$, domain $x \ge -4$") == "f⁻¹(x) = -√(x + 4), domain x ≥ -4"
    assert show(r"$\{-\frac{1}{2},\ 3\}$") == "{-1/2, 3}"


# --------------------------------------------------------------------------- the whole of feedback
@pytest.fixture()
def ready(ws):  # noqa: F811
    s = student(ws, "Ana")
    roster.upsert_student(ws, {**s, "hw": True, "weaknesses": ["Drops negatives"]})
    say(ws, "make an eval with 6 questions on these topics", "Ana")
    return ws


def feedback(ws, typed, notes="", pending=None, text=None):  # noqa: F811
    if pending:
        return offline.handle(offline.Context(ws=ws, text=text, now=NOW, pending=pending))
    return offline.handle(offline.Context(ws=ws, text=notes, now=NOW, kind="feedback", student="Ana", date="2026-10-20", typed=typed))


def test_feedback_logs_everything(ready):
    r = feedback(ready, "missed 1 and 2")
    ana = student(ready, "Ana")
    assert "4 of 6 right" in r.text and not r.needs_claude and r.undo
    weak = [x for x in ana["weaknesses"] if x.startswith("Shaky on ")]
    assert weak and "Drops negatives" in ana["weaknesses"] and any(x.startswith("Solid on ") for x in ana["strengths"])
    assert {"A1.2.1", "A1.2.2"} <= set(ana["covered"])
    assert queued(ready, "Ana")[0] in weak[0] and len(queued(ready, "Ana")) <= 5
    hw = Paper.load((ready / ".work/sources/2026-10-20/Ana_Homework.txt").read_text())
    assert len(hw.qs) == 9 and all(q.key for q in hw.qs)


def test_a_weakness_that_is_gone(ready):
    feedback(ready, "missed 1 and 2")
    r = feedback(ready, "All correct", "No homework")
    ana = student(ready, "Ana")
    assert ana["weaknesses"] == ["Drops negatives"] and len([x for x in ana["strengths"] if x.startswith("Solid on")]) == 1
    assert "Took off the weaknesses" in r.text


def test_the_notes_win(ready):
    r = feedback(ready, "missed 1", "No homework today. We only covered the first topic.")
    assert "A1.2.1" in student(ready, "Ana")["covered"] and "A1.2.2" not in student(ready, "Ana")["covered"]
    assert not (ready / ".work/sources/2026-10-20/Ana_Homework.txt").exists() and not r.files


def test_unsure_answers_are_asked_about_first(ready):
    p = Paper.load((ready / ".work/sources/2026-10-20/Ana_Eval.txt").read_text())
    before = student(ready, "Ana")
    typed = "\n".join(f"{i}. " + ("f(" if i in (2, 5) else "(correct)") for i in range(1, len(p.qs) + 1))
    r = feedback(ready, typed)
    assert r.choices == ["2", "5", "None of them"] and student(ready, "Ana") == before
    done = feedback(ready, "", pending=r.pending, text="5")
    assert "5 of 6 right" in done.text and "**2** ✗" in done.text
    r = feedback(ready, typed.replace("5. f(", "5. (correct)"))
    assert r.choices == ["Right", "Wrong"]
    assert "6 of 6 right" in feedback(ready, "", pending=r.pending, text="Right").text


def test_what_it_cannot_match_changes_nothing(ready):
    before = student(ready, "Ana")
    for typed in ("dunno", "1. 4", "missed 19"):
        r = feedback(ready, typed)
        assert r.needs_claude and student(ready, "Ana") == before, typed


def test_grading_from_the_chat(ready):
    assert "5 of 6 right" in say(ready, "she missed number 4 on the eval", "Ana").text
    n = "\n".join(f"{i}. (correct)" for i in range(1, 7))
    assert "6 of 6 right" in say(ready, f"Grade this eval:\n{n}", "Ana").text
    for text in ("we missed 2 sessions", "question 4 on the eval is wrong", "make 2 more problems like number 4"):
        assert "of 6 right" not in say(ready, text, "Ana").text


def test_final_answers_of_the_lessons_mark_right(ws):  # noqa: F811
    """A lesson problem's own answer, typed back, is never marked wrong."""
    from tutorassist import maps
    from tutorassist.offline import bank
    cat = maps.load(ws)
    bad = []
    for t in list(maps.lesson_index(ws))[::12]:
        for i in bank.items(cat, t):
            kp = grading.key_parts(i.key)
            typed = "; ".join((f"{k}) " if k else "") + grading.final(v)[0].replace("$", "") for k, v in kp.items())
            if mark(i.text, i.key, typed)[0] == WRONG:
                bad.append((i.id, typed))
    assert not bad
