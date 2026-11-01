"""A student with several subjects: the roster shape, the maps engine, the calendar, the API and the agent's script."""
import datetime as dt
import json
import subprocess
import sys
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from tutorassist import calendar_ics, maps, roster, workspace
from tutorassist.config import WorkspaceConfig

TZ = ZoneInfo("America/Chicago")

RILEY = {"name": "Riley", "hw": True, "status": "active",
         "subjects": [
             {"subject": "AP Calculus AB", "days": ["Tue"], "coverNextSession": ["CA.6.1: Accumulation of Change"]},
             {"subject": "AP Physics 1", "days": ["Thu"], "coverNextSession": ["P1.6.3: Angular Momentum and Angular Impulse"]}],
         "strengths": [], "weaknesses": [], "covered": ["CA.1.1", "P1.0.1"]}

# Tue Oct 20 and Thu Oct 22 2026, plus a Saturday makeup with "Physics" in the title
ICS = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//test//EN
BEGIN:VEVENT
UID:tue
DTSTART;TZID=America/Chicago:20261020T220000
DTEND;TZID=America/Chicago:20261020T230000
SUMMARY:Riley
END:VEVENT
BEGIN:VEVENT
UID:thu
DTSTART;TZID=America/Chicago:20261022T203000
DTEND;TZID=America/Chicago:20261022T213000
SUMMARY:Riley
END:VEVENT
BEGIN:VEVENT
UID:sat
DTSTART;TZID=America/Chicago:20261024T100000
DTEND;TZID=America/Chicago:20261024T110000
SUMMARY:Riley - Physics review
END:VEVENT
BEGIN:VEVENT
UID:sun
DTSTART;TZID=America/Chicago:20261025T100000
DTEND;TZID=America/Chicago:20261025T110000
SUMMARY:Riley
END:VEVENT
END:VCALENDAR
"""


@pytest.fixture()
def ws(tmp_path):
    w = tmp_path / "ws"
    workspace.create(w)
    return w


def write_roster(ws, *students):
    roster.save(ws, {"schemaVersion": 4, "lastUpdated": "", "students": [dict(s) for s in students]})


# ------------------------------------------------------------------ roster shape
def test_roster_shape(ws):
    s = roster.normalize_student(RILEY)
    assert "subject" not in s and "coverNextSession" not in s and list(s)[:2] == ["name", "subjects"]
    assert [e["subject"] for e in s["subjects"]] == ["AP Calculus AB", "AP Physics 1"]
    assert s["subjects"][0] == {"subject": "AP Calculus AB", "days": ["Tue"],
                                "coverNextSession": ["CA.6.1: Accumulation of Change"]}
    assert roster.validate({"students": [s]}) == []
    # one subject always folds back into the flat fields
    one = roster.normalize_student({"name": "Ana", "subjects": [{"subject": "Algebra I", "days": ["Mon"],
                                                                   "coverNextSession": ["A1.1.1"]}]})
    assert one["subject"] == "Algebra I" and one["coverNextSession"] == ["A1.1.1"] and "subjects" not in one
    # duplicates are dropped, days are put in week order, unknown days dropped
    s = roster.normalize_student({"name": "X", "subjects": [{"subject": "Geometry", "days": ["Thu", "Mon", "Funday"]},
                                                            {"subject": "geometry"}, {"subject": "SAT Math"}]})
    assert [e["subject"] for e in s["subjects"]] == ["Geometry", "SAT Math"] and s["subjects"][0]["days"] == ["Mon", "Thu"]


def test_roster_validation_catches_mixed_shapes(ws):
    bad = dict(RILEY, subject="AP Calculus AB", coverNextSession=["CA.6.1"])
    errs = roster.validate({"students": [bad]})
    assert any("`subject` belongs inside" in e for e in errs) and any("coverNextSession" in e for e in errs)
    bad = dict(RILEY, subjects=[{"subject": "A", "days": ["Tuesday"], "notes": "x"}])
    errs = " ".join(roster.validate({"students": [bad]}))
    assert "two or more" in errs and "Tuesday" in errs and "notes" in errs
    with pytest.raises(roster.RosterError):
        write_roster(ws, dict(RILEY, coverNextSession=["CA.6.1"]))


def test_editor_save_keeps_each_subjects_maps(ws):
    write_roster(ws, {"name": "Ana", "subject": "Algebra I", "hw": True, "status": "active", "coverNextSession": ["A1.1.1"],
                      "strengths": [], "weaknesses": [], "maps": ["sat-math", "algebra-1"], "covered": ["A1.1.1"]})
    # adding a second subject: Algebra I keeps its maps, the new one starts from its subject
    roster.upsert_student(ws, {"name": "Ana", "subjects": [{"subject": "Algebra I", "coverNextSession": ["A1.1.1"]},
                                                           {"subject": "Geometry", "days": ["Sat"]}]}, "Ana")
    a = roster.load(ws)["students"][0]
    assert a["subjects"][0]["maps"] == ["sat-math", "algebra-1"] and "maps" not in a["subjects"][1]
    assert a["covered"] == ["A1.1.1"] and "maps" not in a
    roster.set_subject_maps(ws, "Ana", "Geometry", ["geometry"])
    # the form doesn't send maps; saving it again keeps both subjects' choices
    roster.upsert_student(ws, {"name": "Ana", "subjects": [{"subject": "Algebra I"}, {"subject": "Geometry"}]}, "Ana")
    a = roster.load(ws)["students"][0]
    assert [e.get("maps") for e in a["subjects"]] == [["sat-math", "algebra-1"], ["geometry"]]
    assert list(a["subjects"][1]) == ["subject", "maps", "coverNextSession"]
    # back to one subject: that subject's maps come along
    roster.upsert_student(ws, {"name": "Ana", "subject": "Geometry"}, "Ana")
    a = roster.load(ws)["students"][0]
    assert a["subject"] == "Geometry" and a["maps"] == ["geometry"] and "subjects" not in a
    # one subject renamed: keeps its maps, as before
    roster.upsert_student(ws, {"name": "Ana", "subject": "Honors Geometry"}, "Ana")
    assert roster.load(ws)["students"][0]["maps"] == ["geometry"]
    with pytest.raises(roster.RosterError):
        roster.set_subject_maps(ws, "Ana", "Chemistry", ["geometry"])


# ------------------------------------------------------------------ maps engine
def test_maps_per_subject(ws):
    cat = maps.load(ws)
    d = roster.normalize_student(RILEY)
    assert maps.subject_label(d) == "AP Calculus AB, AP Physics 1"
    assert maps.maps_for_student(cat, d) == ["calculus-ab", "physics-1"]
    assert maps.next_topics(cat, d, 2, subject="AP Physics 1") == ["P1.0.2", "P1.0.3"]
    assert maps.next_topics(cat, d, 1, subject="calculus-ab") == ["CA.1.2"]  # a map id works too
    with pytest.raises(KeyError):
        maps.next_topics(cat, d, 1, subject="Chemistry")
    subs = maps.progress_by_subject(cat, d)
    assert [(s["subject"], [m["id"] for m in s["maps"]], s["days"]) for s in subs] == [
        ("AP Calculus AB", ["calculus-ab"], ["Tue"]), ("AP Physics 1", ["physics-1"], ["Thu"])]
    assert subs[0]["maps"][0]["done"] == 1 and subs[1]["maps"][0]["done"] == 1
    # each subject's queue shows on its own map
    calc = subs[0]["maps"][0]["units"][5]["topics"]
    assert any(t["id"] == "CA.6.1" and t["queued"] for t in calc)
    # the picker's subjects: one per course, AB and BC apart, no bare "AP Calculus"
    names = maps.subject_names(cat)
    assert "AP Calculus AB" in names and "AP Calculus BC" in names and "AP Physics 1" in names
    assert "AP Calculus" not in names and names.index("Pre-Algebra") < names.index("Algebra I")


def test_which_subjects_a_session_teaches(ws):
    cat = maps.load(ws)
    d = roster.normalize_student(RILEY)
    tue, thu, sat = 1, 3, 5
    assert maps.session_subjects(cat, d, "Riley", tue) == (["AP Calculus AB"], "day")
    assert maps.session_subjects(cat, d, "Riley", thu) == (["AP Physics 1"], "day")
    assert maps.session_subjects(cat, d, "Riley", sat) == (["AP Calculus AB", "AP Physics 1"], "no-day")
    assert maps.session_subjects(cat, d, "Riley – Physics", tue) == (["AP Physics 1"], "title")
    assert maps.session_subjects(cat, d, "Riley calc", thu) == (["AP Calculus AB"], "title")
    assert maps.session_subjects(cat, d, "Riley", tue, chosen=["ap physics 1"]) == (["AP Physics 1"], "chosen")
    # a title naming both (or neither) falls through to the days
    assert maps.session_subjects(cat, d, "Riley calc + physics", thu) == (["AP Physics 1"], "day")
    together = roster.normalize_student({**RILEY, "subjects": [{"subject": "AP Calculus AB"}, {"subject": "AP Physics 1"}]})
    assert maps.session_subjects(cat, together, "Riley", tue) == (["AP Calculus AB", "AP Physics 1"], "together")
    one = {"name": "Ana", "subject": "Algebra I"}
    assert maps.session_subjects(cat, one, "Ana", tue) == (["Algebra I"], "only")


def test_schedule_says_which_subject(ws):
    write_roster(ws, RILEY, {"name": "Ana", "subject": "Algebra I", "hw": True, "status": "active",
                             "coverNextSession": [], "strengths": [], "weaknesses": []})
    calendar_ics.add_manual(ws, "Riley", "2026-10-21", "16:00", "17:00", ["AP Physics 1"])
    cfg = WorkspaceConfig(timezone="America/Chicago")
    cfg.calendar.icsUrl = "https://example.com/cal.ics"
    now = dt.datetime(2026, 10, 19, 8, 0, tzinfo=TZ)
    doc = calendar_ics.refresh(ws, cfg, roster.load(ws)["students"], now=now, fetcher=lambda url: ICS)
    got = {calendar_ics.event_start(e, TZ).strftime("%a"): (e.get("subjects"), e.get("subjectsBy")) for e in doc["events"]}
    assert got == {"Tue": (["AP Calculus AB"], "day"), "Wed": (["AP Physics 1"], "chosen"),
                   "Thu": (["AP Physics 1"], "day"), "Sat": (["AP Physics 1"], "title"),
                   "Sun": (["AP Calculus AB", "AP Physics 1"], "no-day")}
    assert all("chosenSubjects" not in e for e in doc["events"])
    on_disk = json.loads((ws / "schedule.json").read_text())
    assert on_disk["events"][0]["subjects"] == ["AP Calculus AB"]
    # names only (the old call) still works, without subjects
    doc = calendar_ics.refresh(ws, cfg, ["Riley"], now=now, fetcher=lambda url: ICS)
    assert doc["events"][0]["student"] == "Riley" and "subjects" not in doc["events"][0]


# ------------------------------------------------------------------ the agent's script
def run_maplib(ws, *args):
    script = ws / ".claude/skills/subject-maps/scripts/maplib.py"
    return subprocess.run([sys.executable, str(script), *args], cwd=ws, capture_output=True, text=True)


def test_agent_script_with_several_subjects(ws):
    write_roster(ws, RILEY)
    out = run_maplib(ws, "student", "Riley")
    assert out.returncode == 0, out.stderr
    assert "=== AP Calculus AB (on Tue)" in out.stdout and "=== AP Physics 1 (on Thu)" in out.stdout
    assert "Calculus AB (calculus-ab): 1/75" in out.stdout and "Cover Next Session: P1.6.3" in out.stdout
    out = run_maplib(ws, "next", "Riley")
    assert out.returncode != 0 and "--subject" in out.stderr
    out = run_maplib(ws, "next", "Riley", "--subject", "AP Physics 1", "-n", "2")
    assert out.stdout.splitlines()[0].startswith("P1.0.2: ") and len(out.stdout.splitlines()) == 2
    out = run_maplib(ws, "use", "Riley", "calculus-bc", "--keep", "--subject", "AP Calculus AB")
    assert out.returncode == 0, out.stderr
    d = roster.load(ws)["students"][0]
    assert d["subjects"][0]["maps"] == ["calculus-bc", "calculus-ab"] and "maps" not in d["subjects"][1]
    assert roster.validate(roster.load(ws)) == []
    assert run_maplib(ws, "use", "Riley", "physics-1").returncode != 0  # which subject?
    assert run_maplib(ws, "cover", "Riley", "P1.0.2").returncode == 0
    assert "P1.0.2" in roster.load(ws)["students"][0]["covered"]


# ------------------------------------------------------------------ API
@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TUTORASSIST_HOME", str(tmp_path / "home"))
    w = tmp_path / "ws"
    workspace.create(w)
    write_roster(w, RILEY)
    from tutorassist.server import create_app
    with TestClient(create_app(w), base_url="http://127.0.0.1:8787") as c:
        c.headers["x-tutor-token"] = c.get("/").text.split('name="tutor-token" content="')[1].split('"')[0]
        c.ws = w
        yield c


def test_api_with_several_subjects(client):
    st = client.get("/api/state").json()
    assert "AP Calculus BC" in st["subjectNames"] and "AP Calculus" not in st["subjectNames"]
    r = client.get("/api/students/Riley/maps").json()
    assert r["multi"] and [s["subject"] for s in r["subjects"]] == ["AP Calculus AB", "AP Physics 1"]
    assert r["subjects"][1]["next"][0]["id"] == "P1.0.2" and r["subjects"][1]["next"][0]["entry"].startswith("P1.0.2: ")
    # maps are set per subject
    assert client.put("/api/students/Riley/maps", json={"maps": ["calculus-bc"]}).status_code == 400  # which subject?
    r = client.put("/api/students/Riley/maps", json={"maps": ["calculus-bc"], "subject": "AP Calculus AB"}).json()
    assert [m["id"] for m in r["subjects"][0]["maps"]] == ["calculus-bc"] and not r["subjects"][0]["auto"]
    assert r["subjects"][1]["auto"]
    # the student form: drop to one subject and back; the queue and map choice follow the subject
    client.put("/api/roster/student", json={"student": {"name": "Riley", "subject": "AP Calculus AB",
                                                        "coverNextSession": ["CA.6.1: Accumulation of Change"]},
                                            "originalName": "Riley"})
    d = client.get("/api/roster").json()["students"][0]
    assert d["subject"] == "AP Calculus AB" and d["maps"] == ["calculus-bc"] and d["covered"] == ["CA.1.1", "P1.0.1"]
    r = client.put("/api/roster/student", json={"student": {"name": "Riley", "subjects": [
        {"subject": "AP Calculus AB", "coverNextSession": ["CA.6.1"]},
        {"subject": "AP Physics 1", "days": ["Thu"], "coverNextSession": []}]}, "originalName": "Riley"})
    assert r.status_code == 200
    d = client.get("/api/roster").json()["students"][0]
    assert d["subjects"][0]["maps"] == ["calculus-bc"] and d["subjects"][1]["days"] == ["Thu"]
    # a session added by hand can name its subject
    day = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    r = client.post("/api/schedule/manual", json={"student": "Riley", "date": day, "start": "16:00",
                                                  "end": "17:00", "subjects": ["AP Physics 1"]}).json()
    ev = [e for d_ in r["days"] for e in d_["events"] if e["student"] == "Riley"][0]
    assert ev["subjects"] == ["AP Physics 1"] and ev["subjectsBy"] == "chosen"
    docs = client.get("/api/students/Riley/documents").json()
    sess = [x for x in docs["sessions"] if x["date"] == day][0]["session"]
    assert sess["subjects"] == ["AP Physics 1"]


def test_messages_say_which_subject(client, monkeypatch):
    import time
    from pathlib import Path
    monkeypatch.setenv("TUTOR_CLAUDE_BIN", str(Path(__file__).parent / "fake_claude.py"))

    def run(body):
        r = client.post("/api/runs", json=body).json()
        end = time.time() + 20
        while time.time() < end:
            if client.get(f"/api/runs/{r['run']['id']}").json()["run"]["status"] not in ("queued", "running"):
                break
            time.sleep(0.1)
        return json.loads((client.ws / ".fake_last_args.json").read_text())["prompt"]

    # a Thursday not on the calendar: the weekday rule still says Physics
    thu = dt.date(2026, 10, 22).isoformat()
    p = run({"kind": "chat", "text": "make the eval shorter", "student": "Riley", "date": thu})
    assert "That session teaches AP Physics 1 (taught on this weekday)." in p
    p = run({"kind": "feedback", "student": "Riley", "date": dt.date(2026, 10, 20).isoformat(), "notes": "went well"})
    assert "That session teaches AP Calculus AB" in p
