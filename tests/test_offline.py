"""Commands without Claude (tutorassist/offline) and how a run picks who does the work."""
import datetime as dt
import json
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from tutorassist import offline, roster, workspace
from tutorassist.config import WorkspaceConfig
from tutorassist.offline.actions import CantUndo, save_undo
from tutorassist.offline.understand import clauses, find_date, find_times

from test_server import FAKE, wait_done

TZ = ZoneInfo("America/Chicago")
NOW = dt.datetime(2026, 10, 20, 17, 0, tzinfo=TZ)  # a Tuesday
SHEET = """{name} — Guided Worksheet: Equations
Algebra I · Holt Algebra 1 · October 20, 2026
[settings density: normal]

Problem 1. **A1.2.1: Solving Multi-Step Equations**
Practice.
Problem 2. **Solving Equations with Variables on Both Sides**
Practice.
Problem 3. **Solving Absolute-Value Equations**
Practice.

Answer Key
1. x = 2
"""


@pytest.fixture()
def ws(tmp_path, monkeypatch):
    monkeypatch.setenv("TUTORASSIST_HOME", str(tmp_path / "home"))
    ws = tmp_path / "ws"
    workspace.create(ws)
    roster.upsert_student(ws, {"name": "Ana", "subject": "Algebra I", "covered": ["A1.1.1", "A1.1.2"],
                               "coverNextSession": ["A1.2.1: Solving Multi-Step Equations",
                                                    "A1.2.2: Solving Equations with Variables on Both Sides"]})
    roster.upsert_student(ws, {"name": "Ben", "subject": "Geometry"})
    roster.upsert_student(ws, {"name": "Riley", "subject": "", "subjects": [
        {"subject": "AP Calculus AB", "coverNextSession": []}, {"subject": "AP Physics 1", "coverNextSession": []}]})
    d = ws / ".work" / "sources" / "2026-10-20"
    d.mkdir(parents=True)
    (d / "Ana_Guided.txt").write_text(SHEET.format(name="Ana"), encoding="utf-8")
    return ws


def say(ws, text, student=None, **kw):
    return offline.handle(offline.Context(ws=ws, text=text, now=NOW, student=student, date="2026-10-20" if student else None, **kw))


def student(ws, name):
    return next(s for s in roster.load(ws)["students"] if s["name"] == name)


def queued(ws, name):
    return [q.split(":")[0] for q in student(ws, name)["coverNextSession"]]


# ------------------------------------------------------------------ checking off
def test_only_the_first_two(ws):
    r = say(ws, "We only covered the first two", "Ana")
    s = student(ws, "Ana")
    assert {"A1.2.1", "A1.2.2"} <= set(s["covered"]) and "A1.2.5" not in s["covered"]
    q = queued(ws, "Ana")
    assert q[0] == "A1.2.5" and len(q) == 4 and not set(q) & set(s["covered"])  # the third wasn't reached: first next time
    assert not r.needs_claude and r.undo


@pytest.mark.parametrize("text, ids", [
    ("check these off", ["A1.2.1", "A1.2.2", "A1.2.5"]),
    ("we've already covered these. Check them off", ["A1.2.1", "A1.2.2", "A1.2.5"]),
    ("we finished problem 1 and 3", None),
    ("check off everything but the third", ["A1.2.1", "A1.2.2"]),
    ("mark the slope formula as done", ["A1.5.4"]),
    ("check off unit 5", [f"A1.5.{i}" for i in range(1, 12)]),
    ("check off A1.9.4", ["A1.9.4"]),
])
def test_check_off(ws, text, ids):
    before = set(student(ws, "Ana")["covered"])
    say(ws, text, "Ana")
    new = set(student(ws, "Ana")["covered"]) - before
    assert new == set(ids) if ids is not None else new <= {"A1.2.1", "A1.2.5"}


def test_uncheck(ws):
    say(ws, "check off the slope formula", "Ana")
    say(ws, "uncheck the slope formula", "Ana")
    assert "A1.5.4" not in student(ws, "Ana")["covered"]


def test_several_matches_ask_and_change_nothing(ws):
    before = roster.load(ws)
    r = say(ws, "check off inequalities", "Ana")
    assert len(r.choices) > 2 and r.pending and roster.load(ws) == before
    json.dumps(r.pending)  # it's kept with the conversation
    r = say(ws, "1 and 2", pending=r.pending)  # the answer carries the whole message, student included
    assert not r.choices and len(student(ws, "Ana")["covered"]) == 4


def test_cancel_and_a_new_message_instead_of_an_answer(ws):
    q = say(ws, "check off inequalities", "Ana").pending
    before = roster.load(ws)
    assert "nothing changed" in say(ws, "never mind", pending=q).text and roster.load(ws) == before
    assert "Next up" in say(ws, "what's next?", "Ana", pending=q).text


def test_a_big_range_asks_first(ws):
    r = say(ws, "check off everything before exponential functions", "Ana")
    assert "All of them?" in r.text and len(r.choices) == 2
    assert len(student(ws, "Ana")["covered"]) == 2
    say(ws, "yes", pending=r.pending)
    assert len(student(ws, "Ana")["covered"]) > 40


def test_unknown_topic_is_left_alone(ws):
    before = roster.load(ws)
    r = say(ws, "check off underwater basket weaving", "Ana")
    assert r.needs_claude and roster.load(ws) == before


@pytest.mark.parametrize("text", ["don't check off anything", "delete Ana", "asdf qwer", "could you add visuals to the eval", "make the equations stick out",
                                  "write a note to her parents", "grade this homework", "she did great today"])
def test_what_it_cannot_do_changes_nothing(ws, text):
    before = roster.load(ws)
    r = say(ws, text, "Ana")
    assert r.needs_claude and roster.load(ws) == before and not r.undo


@pytest.mark.parametrize("text", [
    "we haven't covered the slope formula", "if she finishes the slope formula, check it off", "once we finish these check them off",
    "should I check off the slope formula?", "he said he covered the slope formula at school but I doubt it", "we'll cover the slope formula next time",
    "we covered half of the slope formula", "we almost finished the slope formula", "she hasn't mastered the slope formula",
    "we need to cover the slope formula", "we did not check off the slope formula", "check off the slope formula tomorrow",
    "don't teach the slope formula next session", "check off SAT math",
    "check off the slope formula for Ana and midpoints for Ben", "she's not done with exponents", "we covered these last tuesday"])
def test_what_has_not_happened_is_never_checked_off(ws, text):
    say(ws, text, "Ana")
    assert student(ws, "Ana")["covered"] == ["A1.1.1", "A1.1.2"] and not student(ws, "Ben").get("covered")


def test_each_student_gets_their_own_topics(ws):
    say(ws, "we covered the slope formula and Ben covered midpoints", "Ana")
    assert "A1.5.4" in student(ws, "Ana")["covered"] and student(ws, "Ben")["covered"] == ["GE.1.3"]
    r = say(ws, "Ana and Ben both covered these")  # Ben has no worksheet, and Ana's topics aren't his
    assert "worksheet for Ben" in r.text and r.choices and student(ws, "Ben")["covered"] == ["GE.1.3"]


def test_part_of_a_message_is_left_for_claude(ws):
    r = say(ws, "Add visuals to the eval and check off points, lines, and planes", "Ben")
    assert "GE.1.1" in student(ws, "Ben")["covered"]
    assert r.needs_claude and "add visuals to the eval" in r.text.lower()


# ------------------------------------------------------------------ the next session
def test_next_and_queue(ws):
    r = say(ws, "What's next?", "Ana")
    assert "A1.2.1" in r.text and "/api/lessons/A1.2.1/pdf" in r.text and not r.undo
    say(ws, "next session let's do point-slope form", "Ana")
    assert queued(ws, "Ana")[0] == "A1.5.7"
    say(ws, "check these off and cover what's next for next session", "Ana")
    assert not set(queued(ws, "Ana")) & set(student(ws, "Ana")["covered"])


def test_subjects_stay_apart(ws):
    r = say(ws, "what's next in physics?", "Riley")
    assert "P1." in r.text and "CA." not in r.text
    say(ws, "For physics, next session do torque", "Riley")
    calc, phys = student(ws, "Riley")["subjects"]
    assert phys["coverNextSession"][0].startswith("P1.5.3") and not calc.get("coverNextSession")


def test_name_in_the_message_wins(ws):
    say(ws, "check off points, lines, and planes for Ben", "Ana")
    assert "GE.1.1" in student(ws, "Ben")["covered"] and "GE.1.1" not in student(ws, "Ana")["covered"]


def test_no_student_asks_who(ws):
    r = say(ws, "check off A1.5.4")
    assert r.choices == ["Ana", "Ben", "Riley"]
    say(ws, "Ana", pending=r.pending)
    assert "A1.5.4" in student(ws, "Ana")["covered"]


# ------------------------------------------------------------------ notes, settings, sessions, looking things up
def test_notes_and_settings(ws):
    say(ws, "add a weakness: drops negative signs", "Ana")
    say(ws, "she struggles with word problems", "Ana")
    assert student(ws, "Ana")["weaknesses"] == ["Drops negative signs.", "Struggles with word problems."]
    say(ws, "pause Ben")
    assert student(ws, "Ben")["status"] == "paused"
    say(ws, "set Ben to Algebra II")
    assert student(ws, "Ben")["subject"] == "Algebra II" and queued(ws, "Ben")[0].startswith("A2.")


def test_add_and_cancel_a_session(ws):
    r = say(ws, "Add a session with Ben tomorrow 3-4:30pm")
    assert r.schedule_changed and "3:00 PM–4:30 PM" in r.text
    [m] = json.loads((ws / ".tutor" / "manual_sessions.json").read_text())
    assert (m["student"], m["date"], m["start"], m["end"]) == ("Ben", "2026-10-21", "15:00", "16:30")
    offline.undo(ws, _saved(ws, r))
    assert "Ben" not in (ws / ".tutor" / "manual_sessions.json").read_text()


def _saved(ws, r, rid="run1"):
    save_undo(ws, rid, r.undo)
    return rid


def test_lookups(ws):
    assert "Solving Absolute-Value Equations" in say(ws, "what did we cover today?", "Ana").text
    assert "2 of 89" in say(ws, "how far along is she?", "Ana").text
    assert "Not yet" in say(ws, "have we covered the slope formula?", "Ana").text
    for who in (None, "Ana"):  # any course's lesson, whoever is selected
        assert "/api/lessons/PC.4.3/pdf" in say(ws, "show the lesson on the unit circle", who).text
    assert "without Claude" in say(ws, "help").text


# ------------------------------------------------------------------ undo
def test_undo(ws):
    before = student(ws, "Ana")
    rid = _saved(ws, say(ws, "we only covered the first two", "Ana"))
    assert student(ws, "Ana") != before
    offline.undo(ws, rid)
    assert student(ws, "Ana") == before
    with pytest.raises(CantUndo):
        offline.undo(ws, rid)


def test_undo_refuses_when_the_student_changed_since(ws):
    rid = _saved(ws, say(ws, "we only covered the first two", "Ana"))
    say(ws, "add a strength: quick with integers", "Ana")
    now = student(ws, "Ana")
    with pytest.raises(CantUndo):
        offline.undo(ws, rid)
    assert student(ws, "Ana") == now


# ------------------------------------------------------------------ the pieces
def test_worksheet_headings(ws):
    from tutorassist import maps
    from tutorassist.offline.topics import Finder
    cat = maps.load(ws)
    f = Finder(cat, {"name": "X", "subject": "AP Calculus AB", "coverNextSession": []}, ws)
    for head, want in {
        "§8.3 Volumes: Washer Cross Sections": ["CA.8.10"],
        "§7.4 Separable Equations: Initial Value Problems": ["CA.7.5"],
        "§7.1 Slope Fields and Euler's Method: Slope Fields": ["CA.7.2"],
        "§2-4 Slope Fields": ["CA.7.2"],  # the title settles it, whatever the number
        "Physics Review: Kinematics": [],
        "Equation sheet": [],
    }.items():
        assert f._heading(head, ["Demana-Calc"]) == want, head


@pytest.mark.parametrize("text, n", [("check these off and plan what's next", 2), ("We covered slope, intercepts, and graphing", 1),
                                     ("For progress, check off slope", 1), ("Great! Update her progress. No homework", 3)])
def test_clauses(text, n):
    assert len(clauses(text)) == n


def test_dates_and_times():
    d = NOW.date()
    assert find_date("tomorrow", d)[0] == dt.date(2026, 10, 21)
    assert find_date("on friday", d)[0] == dt.date(2026, 10, 23)
    assert find_date("last tuesday", d)[0] == dt.date(2026, 10, 13)
    assert find_date("two weeks ago", d, past=True)[0] == dt.date(2026, 10, 6)
    assert find_date("1/5", d)[0] == dt.date(2027, 1, 5)
    assert find_times("3-4:30pm")[:3] == (15 * 60, 16 * 60 + 30, False)
    assert find_times("at 10am for 90 minutes")[:3] == (600, 690, False)
    assert find_times("at 5")[:3] == (17 * 60, 18 * 60, True)
    assert find_times("11-1")[:3] == (11 * 60, 13 * 60, False)


# ------------------------------------------------------------------ in the app
@pytest.fixture()
def app(ws, monkeypatch):
    monkeypatch.setenv("TUTOR_CLAUDE_BIN", FAKE)
    for k in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://127.0.0.1:9")  # nothing listens here: offline
    from tutorassist.server import create_app
    with TestClient(create_app(ws), base_url="http://127.0.0.1:8787") as c:
        c.headers["x-tutor-token"] = c.get("/").text.split('name="tutor-token" content="')[1].split('"')[0]
        c.ws = ws
        yield c


def chat(c, text, conv=None, **kw):
    r = c.post("/api/runs", json={"kind": "chat", "text": text, "conversationId": conv, **kw})
    assert r.status_code == 200, r.text
    return wait_done(c, r.json()["run"]["id"])["run"]


def test_offline_run_undo_and_send_on(app, monkeypatch):
    run = chat(app, "check off points, lines, and planes and redraw the eval with colors", student="Ben", date="2026-10-20")
    assert (run["engine"], run["status"], run["canUndo"], run["needsClaude"]) == ("offline", "done", True, True)
    assert run["rosterChanges"] and app.get("/api/state").json()["online"] is False
    assert app.post(f"/api/runs/{run['id']}/claude").status_code == 409  # still offline
    assert not (app.ws / ".fake_last_args.json").exists()  # Claude never started

    monkeypatch.delenv("ANTHROPIC_BASE_URL")
    assert app.get("/api/online").json() == {"online": True}
    r = app.post(f"/api/runs/{run['id']}/claude").json()
    done = wait_done(app, r["run"]["id"])["run"]
    assert done["engine"] == "claude" and done["conversationId"] == run["conversationId"]
    prompt = json.loads((app.ws / ".fake_last_args.json").read_text())["prompt"]
    assert "don't repeat it" in prompt and "Checked off for Ben" in prompt  # what's done already
    assert "The tutor has Ben selected" in prompt and prompt.rstrip().endswith("redraw the eval with colors")
    assert not app.get(f"/api/runs/{run['id']}").json()["run"]["needsClaude"]


def test_an_answer_sends_the_whole_message_on(app, monkeypatch):
    run = chat(app, "check off inequalities and redraw the eval with colors", student="Ana")
    run = chat(app, "all", conv=run["conversationId"], student="Ana")
    assert run["needsClaude"] and run["canUndo"]
    monkeypatch.delenv("ANTHROPIC_BASE_URL")
    r = app.post(f"/api/runs/{run['id']}/claude").json()
    done = wait_done(app, r["run"]["id"])["run"]
    assert done["prompt"] == "check off inequalities and redraw the eval with colors"
    assert "Checked off for Ana" in json.loads((app.ws / ".fake_last_args.json").read_text())["prompt"]


def test_undo_button(app):
    run = chat(app, "check off points, lines, and planes", student="Ben")
    r = app.post(f"/api/runs/{run['id']}/undo")
    assert r.status_code == 200 and r.json()["run"]["undone"] and not r.json()["run"]["canUndo"]
    assert not student(app.ws, "Ben").get("covered")
    assert app.post(f"/api/runs/{run['id']}/undo").status_code == 409


def test_question_and_answer_in_one_conversation(app):
    run = chat(app, "check off inequalities", student="Ana")
    assert run["choices"] and not run["canUndo"]
    run = chat(app, "2", conv=run["conversationId"], student="Ana")
    assert run["canUndo"] and len(student(app.ws, "Ana")["covered"]) == 3
    run = chat(app, "undo", conv=run["conversationId"], student="Ana")
    assert len(student(app.ws, "Ana")["covered"]) == 2


def test_offline_prep_feedback_and_syllabus(app):
    r = app.post("/api/runs", json={"kind": "prep", "date": "2026-10-20", "students": ["Ana"]}).json()
    run = wait_done(app, r["run"]["id"])["run"]
    assert run["engine"] == "offline" and not run["needsClaude"] and run["canUndo"]
    assert [f.split("_")[-1] for f in run["files"]] == ["Guided.pdf", "Eval.pdf", "Answers.pdf"] and "A1.2.1" in (app.ws / ".work/sources/2026-10-20/Ana_Guided.txt").read_text()
    r = app.post("/api/runs", json={"kind": "feedback", "student": "Ana", "date": "2026-10-20", "answers": "missed 2",
                                    "notes": "We only covered the first two."}).json()
    run = wait_done(app, r["run"]["id"])["run"]
    ana = student(app.ws, "Ana")
    assert {"A1.2.1", "A1.2.2"} <= set(ana["covered"]) and "A1.2.6" not in ana["covered"] and "right**" in run["summary"] and not run["needsClaude"]
    assert any("Shaky on" in x for x in ana["weaknesses"])
    r = app.post("/api/maps/syllabus", json={"name": "Class", "text": "Unit 1: Limits"})
    if r.status_code != 404:
        assert "needs Claude" in wait_done(app, r.json()["run"]["id"])["run"]["summary"]


def test_always_on_this_computer(app, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_BASE_URL")
    assert chat(app, "what's next?", student="Ana")["engine"] == "claude"
    cfg = app.get("/api/state").json()["config"]
    assert cfg["engine"] == "auto"
    c = WorkspaceConfig.load(app.ws)
    c.engine = "offline"
    c.save(app.ws)
    assert chat(app, "what's next?", student="Ana")["engine"] == "offline"
