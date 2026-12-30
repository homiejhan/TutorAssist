"""The safety net under roster.json, books.json and the tutor's maps (guard.py)."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tutorassist import guard, maps, roster, workspace
from tutorassist.offline import model

FAKE = str(Path(__file__).parent / "fake_claude.py")
NOTE = 'factor trees, then a "shared / left over" table'


@pytest.fixture()
def ws(tmp_path):
    w = tmp_path / "ws"
    workspace.create(w)
    roster.upsert_student(w, {"name": "Ana", "subject": "Algebra I", "hw": True})
    roster.upsert_student(w, {"name": "Ben", "subject": "Geometry", "strengths": ["solid on proofs"]})
    return w


@pytest.fixture()
def client(ws, tmp_path, monkeypatch):
    monkeypatch.setenv("TUTORASSIST_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("TUTOR_CLAUDE_BIN", FAKE)
    from tutorassist.server import create_app
    with TestClient(create_app(ws), base_url="http://127.0.0.1:8787") as c:
        c.headers["x-tutor-token"] = c.get("/").text.split('name="tutor-token" content="')[1].split('"')[0]
        c.ws = ws
        yield c


def names(ws):
    return [s["name"] for s in roster.load(ws)["students"]]


def break_it(ws):
    p = ws / "roster.json"
    p.write_text(p.read_text().replace('"solid on proofs"', '"' + NOTE + '"'))


def run(c, text, conv=None):
    r = c.post("/api/runs", json={"kind": "chat", "text": text, **({"conversationId": conv} if conv else {})}).json()
    end = time.time() + 30
    while time.time() < end:
        got = c.get(f"/api/runs/{r['run']['id']}").json()
        if got["run"]["status"] not in ("queued", "running"):
            return got["run"], got["events"], r["conversation"]["id"]
        time.sleep(.1)
    raise AssertionError("run did not finish")


def states(events):
    return [e["state"] for e in events if e["t"] == "guard"]


# --------------------------------------------------------------------------- finding it
def test_the_quote_that_hid_every_student(ws):
    break_it(ws)
    f = guard.check(ws, "roster.json")
    assert f.unreadable and "Expecting ',' delimiter" in f.text and "line" in f.text
    assert 'then a " <<HERE>> shared / left over' in f.spot
    assert "curly quotes" in f.hint and '\\"' in f.hint
    assert f.spot in guard.explain([f]) and f.hint in guard.send_back([f])


@pytest.mark.parametrize("raw, word", [
    (b'{"students": [{"name": "\\sqrt"}]}', "doubled"),
    (b'{"students": [{"name": "a\nb"}]}', "one line"),
    (b'{"students": []}}', "after the end"),
    (b'{"students": [}', "missing or extra"),
    (b'{"students": ["\xff"]}', "UTF-8"),
    (b'', "missing or extra"),
])
def test_other_ways_to_break_it(ws, raw, word):
    (ws / "roster.json").write_bytes(raw)
    f = guard.check(ws, "roster.json")
    assert f.unreadable and word in f.hint
    with pytest.raises(roster.RosterError):
        roster.load(ws)


def test_odd_shapes_are_faults_not_crashes(ws):
    for raw in ("[]", "3", '{"students": [1]}', '{"students": {}}'):
        (ws / "roster.json").write_text(raw)
        assert guard.check(ws, "roster.json")


def test_only_the_three_kinds_of_file_are_guarded(ws):
    assert guard.guarded(ws, ws / "roster.json") == "roster.json" == guard.guarded(ws, "roster.json")
    assert guard.guarded(ws, "maps/custom/x.json") == "maps/custom/x.json"
    for other in ("schedule.json", "maps/default/algebra-1.json", ".tutor/config.json", "/etc/roster.json", "../roster.json"):
        assert guard.guarded(ws, other) is None


def hook(ws, path):
    ev = {"tool_name": "Edit", "tool_input": {"file_path": str(path)}, "cwd": str(ws)}
    r = subprocess.run([sys.executable, "-m", "tutorassist.studio.hook"], input=json.dumps(ev), text=True, capture_output=True,
                       env={**os.environ, "TUTORASSIST_WORKSPACE": str(ws)}, check=True)
    return r.stdout.strip()


def test_hook_tells_the_agent_at_once(ws):
    assert hook(ws, ws / "roster.json") == ""
    break_it(ws)
    got = json.loads(hook(ws, ws / "roster.json"))
    assert got["decision"] == "block" and "<<HERE>>" in got["reason"] and "fix it now" in got["reason"]
    (ws / "schedule.json").write_text("{")
    assert hook(ws, ws / "schedule.json") == ""  # the app's own file


# --------------------------------------------------------------------------- a run that breaks it
def test_sent_back_and_fixed(client, monkeypatch):
    monkeypatch.setenv("FAKE_FIX", "yes")
    r, events, _ = run(client, "break the roster")
    assert r["status"] == "done" and states(events) == ["caught", "fixed"]
    assert not [e for e in events if e["t"] == "error"]
    ana = roster.load(client.ws)["students"][0]
    assert ana["weaknesses"] == ['wants a "shared / left over" table'] and names(client.ws) == ["Ana", "Ben"]
    assert r["summary"].startswith("**Roster changes**") and "Fixed." not in r["summary"]  # the report is still the run's own
    assert {"name": "Ana", "change": "updated", "fields": ["weaknesses", "covered"]} in r["rosterChanges"]
    sent = json.loads((client.ws / ".fake_last_args.json").read_text())
    assert "--resume" in sent["args"] and "<<HERE>>" in sent["prompt"]


def test_a_second_try(client, monkeypatch):
    monkeypatch.setenv("FAKE_FIX", "second")
    _, events, _ = run(client, "break the roster")
    assert states(events) == ["caught", "fixed"] and (client.ws / ".fake_sent_back").read_text() == "2"


@pytest.mark.parametrize("fix, tries", [("", "2"), ("down", "1")])
def test_put_back_when_it_cannot_be_fixed(client, monkeypatch, fix, tries):
    monkeypatch.setenv("FAKE_FIX", fix)
    r, events, conv = run(client, "break the roster")
    assert (client.ws / ".fake_sent_back").read_text() == tries  # no point asking again with no connection
    assert states(events) == ["caught", "restored"] and "last good copy" in r["summary"]
    ana = roster.load(client.ws)["students"][0]
    assert ana["covered"] == ["A1.1.1"] and ana["weaknesses"] == []  # only the bad edit is gone, not the step before it
    assert names(client.ws) == ["Ana", "Ben"]
    broken = list((client.ws / ".tutor/backups/broken").glob("roster-*.json"))
    assert len(broken) == 1 and '"shared / left over"' in broken[0].read_text()
    run(client, "hello", conv)  # Claude's session thinks its note was saved: it's told otherwise, once
    assert "last good copy" in json.loads((client.ws / ".fake_last_args.json").read_text())["prompt"]
    run(client, "hello again", conv)
    assert "last good copy" not in json.loads((client.ws / ".fake_last_args.json").read_text())["prompt"]


def test_a_broken_rule_is_sent_back_too(client, monkeypatch):
    monkeypatch.setenv("FAKE_FIX", "yes")
    _, events, _ = run(client, "break the roster rules")
    assert states(events) == ["caught", "fixed"]
    assert roster.validate(roster.load(client.ws)) == []


def test_a_run_is_not_blamed_for_an_old_problem(client):
    p = client.ws / "roster.json"
    d = json.loads(p.read_text())
    d["students"][1]["nickname"] = "Benny"
    p.write_text(json.dumps(d, indent=2))
    _, events, _ = run(client, "hello")
    assert states(events) == [] and "nickname" in p.read_text()


# --------------------------------------------------------------------------- broken between runs
def test_students_stay_and_saving_works(client):
    assert client.get("/api/state").json()["notice"] is None
    guard.keep(client.ws)
    break_it(client.ws)
    got = client.get("/api/roster").json()
    assert [s["name"] for s in got["students"]] == ["Ana", "Ben"] and "not valid JSON" in got["error"]
    assert client.put("/api/roster/student", json={"student": {"name": "Cy", "subject": "Geometry"}}).status_code == 200
    assert names(client.ws) == ["Ana", "Ben", "Cy"]
    assert "last good copy" in client.get("/api/state").json()["notice"]["text"]


def test_a_run_starts_by_putting_it_back(client):
    guard.keep(client.ws)
    break_it(client.ws)
    r, events, _ = run(client, "hello")
    assert states(events)[:1] == ["restored"] and names(client.ws) == ["Ana", "Ben"]


def test_missing_and_no_copy(ws):
    (ws / "roster.json").unlink()
    assert guard.heal(ws, 0) == []  # nothing to put back: a workspace without a roster stays one
    roster.save(ws, {"schemaVersion": 4, "students": [{"name": "Ana", "status": "active"}]})
    guard.keep(ws)
    (ws / "roster.json").unlink()
    assert len(guard.heal(ws, 0)) == 1 and names(ws) == ["Ana"]


def test_books_and_maps_too(ws):
    b, m = ws / "books.json", ws / "maps/custom/mine.json"
    m.write_text('{"id": "mine"}')
    guard.keep(ws)
    good = b.read_text()
    b.write_text(good[:-5])
    m.write_text('{"id": "mine"')
    (ws / "maps/custom/new.json").write_text("{")  # never had a good version: left for the Maps page to report
    assert len(guard.heal(ws, 0)) == 2
    assert b.read_text() == good and m.read_text() == '{"id": "mine"}' and (ws / "maps/custom/new.json").read_text() == "{"
    m.unlink()
    guard.keep(ws)
    assert guard.heal(ws, 0) == [] and not m.exists()  # a map the tutor removed doesn't come back


def test_a_file_being_saved_is_left_alone(ws, monkeypatch):
    guard.keep(ws)
    p = ws / "roster.json"
    good = p.read_text()
    p.write_text(good[:50])
    monkeypatch.setattr(guard.time, "sleep", lambda s: p.write_text(good))  # the editor finishes
    assert guard.heal(ws) == [] and p.read_text() == good and not (ws / ".tutor/backups/broken").exists()


def test_history_is_kept_and_pruned(ws, monkeypatch):
    monkeypatch.setattr(guard, "KEEP_HISTORY", 3)
    d = ws / ".tutor/backups/history"
    d.mkdir(parents=True)
    for i in range(5):
        (d / f"roster-2026010{i}-000000.json").write_text("{}")
    guard.keep(ws, frozenset(), history=True)
    guard.keep(ws, frozenset(), history=True)  # unchanged: no second copy
    kept = sorted(p.name for p in d.iterdir())
    assert len(kept) == 3 and kept[0] == "roster-20260103-000000.json"
    assert (d / kept[-1]).read_bytes() == (ws / "roster.json").read_bytes()


def test_setup_never_takes_a_damaged_roster_for_an_empty_one(ws):
    break_it(ws)
    assert not workspace.only_sample_students(ws)


# --------------------------------------------------------------------------- the app and the local model
def test_what_the_app_writes_is_always_readable(ws):
    nasty = [NOTE, "back\\slash \\frac{1}{2}", "“curly” ‘quotes’", "tab\tand é ≤ 中", '{"a": [1,}', '"', "\\"]
    roster.upsert_student(ws, {"name": "Ana", "subject": "Algebra I", "weaknesses": nasty})
    assert guard.check(ws, "roster.json") is None
    assert roster.load(ws)["students"][0]["weaknesses"] == nasty
    data = maps._roster(ws)
    maps._save_roster(ws, data)  # the agent's own check-off command
    assert guard.check(ws, "roster.json") is None


def test_the_local_model_is_told_what_broke(monkeypatch):
    m, asked = model.Model("x"), []
    replies = iter(['{"text": "a "shared" table"}', '{"text": "fine"}'])
    monkeypatch.setattr(m, "chat", lambda system, user, **kw: asked.append(user) or next(replies))
    assert m.ask("s", "u", {"required": ["text"]}) == {"text": "fine"}
    assert len(asked) == 2 and "Expecting ',' delimiter" in asked[1] and 'right after' in asked[1]
