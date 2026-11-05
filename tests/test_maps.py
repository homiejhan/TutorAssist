"""Subject maps: the shipped maps, the engine, the roster fields, the API and the agent's script."""
import json
import shutil
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from tutorassist import maps, roster, workspace


@pytest.fixture()
def ws(tmp_path):
    w = tmp_path / "ws"
    workspace.create(w)
    return w


def test_shipped_maps_are_clean(ws):
    cat = maps.load(ws)
    errors, warnings = maps.lint(cat)
    assert errors == [] and warnings == []
    ids = {m.id for m in cat.maps.values()}
    assert {"pre-algebra", "algebra-1", "geometry", "algebra-2", "precalculus", "calculus-ab", "calculus-bc",
            "sat-math", "physics-1"} <= ids
    # physics topics build on the math maps (no book is linked yet)
    p1 = cat.maps["physics-1"].topic_ids()
    assert len(p1) >= 50 and any(p.startswith(("GE.", "A1.", "PC.")) for t in p1 for p in cat.topics[t].prereqs)
    # every topic of AB is on BC, and BC adds its own BC topics
    ab, bc = cat.maps["calculus-ab"].topic_ids(), cat.maps["calculus-bc"].topic_ids()
    assert set(ab) <= set(bc)
    assert {cat.topics[t].course for t in ab} == {"AB"}
    assert {"BC", "beyond"} <= {cat.topics[t].course for t in bc}
    # the agent gets the engine as the subject-maps skill script
    assert (ws / ".claude/skills/subject-maps/scripts/maplib.py").read_text() == open(maps.__file__).read()
    assert (ws / ".claude/skills/subject-maps/SKILL.md").exists()


def test_subject_picks_the_map(ws):
    cat = maps.load(ws)
    pick = lambda subj: maps.maps_for_student(cat, {"subject": subj})  # noqa: E731
    assert pick("Algebra I") == ["algebra-1"]
    assert pick("Pre-Calculus") == ["precalculus"]
    assert pick("AP Calculus BC") == ["calculus-bc"]
    assert pick("Calculus") == ["calculus-ab"]
    assert pick("SAT Math / Algebra II") == ["sat-math", "algebra-2"]
    assert pick("Algebra 2/Trig") == ["algebra-2"]
    assert pick("5th Grade Math") == ["pre-algebra"]
    assert pick("AP Physics 1") == ["physics-1"] and pick("AP Physics 2") == []
    assert pick("Underwater basket weaving") == []
    # an explicit `maps` wins over the subject
    assert maps.maps_for_student(cat, {"subject": "Algebra I", "maps": ["geometry"]}) == ["geometry"]


def test_legacy_textbook_cites_resolve(ws):
    cat = maps.load(ws)
    # cites copied from real roster entries written before maps existed
    for cite in ["Holt-A1 §5-2: Solving Systems by Substitution", "Foerster-AT §8-4: Radical Equations",
                 "Jacobs-Geo Ch. 3 L. 6: Linear Pairs and Vertical Angles", "Larson-PWL §1.4: Shifting, Reflecting, and Stretching Graphs",
                 "Blakely-ACA §4.2: Factoring by Grouping", "Jacobs-Geo Ch. 15: Geometric Solids"]:
        assert maps.resolve(cat, cite), cite
    tid = maps.resolve(cat, "Holt-A1 §5-2: Solving Systems by Substitution")[0]
    assert maps.resolve(cat, maps.entry_for(cat, tid, "Holt-A1")) == [tid]
    assert maps.entry_for(cat, tid, "Holt-A1").endswith("(Holt-A1 §5-2)")
    assert maps.resolve(cat, "Something no map teaches at all") == []
    # without a student book, an Algebra I topic cites the Algebra I map's own book first
    assert maps.entry_for(cat, "A1.9.4") == "A1.9.4: Factoring ax² + bx + c (Holt-A1 §7-4)"
    assert maps.entry_for(cat, "A1.9.4", "Blakely-ACA").endswith("(Blakely-ACA §4.4)")
    assert maps.entry_for(cat, "A1.9.4", "Stewart-ET").endswith("(Holt-A1 §7-4)")  # book lacks it


def test_next_topics_and_progress(ws):
    cat = maps.load(ws)
    order = cat.maps["algebra-1"].topic_ids()
    s = {"name": "Jo", "subject": "Algebra I", "covered": order[:3]}
    assert maps.next_topics(cat, s, 2) == order[3:5]
    assert maps.next_topics(cat, s, 2, skip={order[3]}) == order[4:6]
    p = maps.progress(cat, {**s, "coverNextSession": [maps.entry_for(cat, order[3])]})[0]
    assert (p["done"], p["total"]) == (3, len(order))
    first = [t for u in p["units"] for t in u["topics"]]
    assert first[3]["queued"] and not first[3]["covered"] and first[0]["covered"]
    assert maps.up_to(cat, "algebra-1", order[4]) == order[:5]
    # SAT topics are subject topics, so SAT progress counts on the subject map too
    sat = cat.maps["sat-math"].topic_ids()
    shared = [t for t in sat if t in order][:2]
    pa = maps.progress(cat, {"subject": "Algebra I", "covered": shared})[0]
    assert pa["done"] == 2


def test_roster_keeps_map_fields(ws):
    roster.upsert_student(ws, {"name": "Jo", "subject": "Algebra I", "covered": ["A1.1.1", "A1.1.1", " "], "maps": ["algebra-1"]})
    s = roster.load(ws)["students"][0]
    assert s["covered"] == ["A1.1.1"] and s["maps"] == ["algebra-1"]
    # the student form doesn't send them: saving it keeps the ticks
    roster.upsert_student(ws, {"name": "Jo", "subject": "Algebra I", "strengths": ["x"]}, "Jo")
    s = roster.load(ws)["students"][0]
    assert s["covered"] == ["A1.1.1"] and s["strengths"] == ["x"]
    roster.set_ids(ws, "Jo", "covered", [])
    assert "covered" not in roster.load(ws)["students"][0]
    assert roster.validate({"students": [{"name": "A", "status": "active", "covered": "A1.1.1"}]})


def test_agent_script(ws):
    roster.upsert_student(ws, {"name": "Jo", "subject": "Geometry"})
    script = ws / ".claude/skills/subject-maps/scripts/maplib.py"
    run = lambda *a: subprocess.run([sys.executable, str(script), *a], cwd=ws, capture_output=True, text=True)  # noqa: E731
    first = maps.load(ws).maps["geometry"].topic_ids()[:2]
    assert run("cover", "Jo", *first).returncode == 0
    assert roster.load(ws)["students"][0]["covered"] == first
    out = run("next", "Jo", "-n", "1").stdout.strip()
    assert out.startswith(maps.load(ws).maps["geometry"].topic_ids()[2] + ": ")
    assert run("cover", "Jo", "NOPE.1.1").returncode != 0
    assert run("use", "Jo", "sat-math").returncode == 0
    assert roster.load(ws)["students"][0]["maps"] == ["sat-math"]
    assert run("use", "Jo").returncode == 0 and "maps" not in roster.load(ws)["students"][0]
    # --keep puts the new map first and keeps the ones picked from the subject
    assert run("use", "Jo", "algebra-1", "--keep").returncode == 0
    assert roster.load(ws)["students"][0]["maps"] == ["algebra-1", "geometry"]
    assert "GE." in run("topic", first[0]).stdout and "book:" in run("topic", first[0]).stdout
    assert run("lint").returncode == 0


def test_custom_map_reuses_topics(ws):
    custom = {"id": "lincoln-geo", "name": "Lincoln Geometry", "kind": "syllabus", "subjects": [],
              "units": [{"title": "Unit 1", "topics": ["GE.1.1", {"id": "X.lincoln-geo.1.1", "title": "Class Project",
                                                                     "summary": "s", "prereqs": ["GE.1.1"]}]}]}
    (ws / "maps/custom/lincoln-geo.json").write_text(json.dumps(custom))
    cat = maps.load(ws)
    assert maps.lint(cat)[0] == []
    s = {"subject": "Geometry", "maps": ["lincoln-geo"], "covered": ["GE.1.1"]}
    assert maps.next_topics(cat, s, 5) == ["X.lincoln-geo.1.1"]
    # an update re-installs the shipped maps but leaves the tutor's own alone
    workspace.sync_maps(ws)
    assert (ws / "maps/custom/lincoln-geo.json").exists()
    bad = {**custom, "id": "bad", "units": [{"title": "U", "topics": ["GE.99.99", {"id": "GE.1.1", "title": "dup"}]}]}
    (ws / "maps/custom/bad.json").write_text(json.dumps(bad))
    errs = maps.lint(maps.load(ws))[0]
    assert any("GE.99.99" in e for e in errs) and any("defined twice" in e for e in errs)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TUTORASSIST_HOME", str(tmp_path / "home"))
    w = tmp_path / "ws"
    workspace.create(w)
    roster.upsert_student(w, {"name": "Ana", "subject": "Algebra I", "hw": True})
    from tutorassist.server import create_app
    with TestClient(create_app(w), base_url="http://127.0.0.1:8787") as c:
        c.headers["x-tutor-token"] = c.get("/").text.split('name="tutor-token" content="')[1].split('"')[0]
        c.ws = w
        yield c


def test_maps_api(client):
    ms = client.get("/api/maps").json()
    assert ms["errors"] == [] and any(m["id"] == "algebra-1" for m in ms["maps"])
    v = client.get("/api/maps/algebra-1").json()
    assert v["units"][0]["topics"][0]["sections"]
    assert client.get("/api/maps/nope").status_code == 404
    r = client.get("/api/students/Ana/maps").json()
    assert r["auto"] and r["maps"][0]["id"] == "algebra-1" and r["next"][0]["id"] == "A1.1.1"
    first = client.get("/api/maps/algebra-1").json()["units"][0]["topics"]
    r = client.put("/api/students/Ana/covered", json={"covered": [first[0]["id"]]}).json()
    assert r["maps"][0]["done"] == 1 and r["next"][0]["id"] == first[1]["id"]
    assert client.put("/api/students/Ana/covered", json={"covered": ["NOPE.1"]}).status_code == 400
    r = client.put("/api/students/Ana/maps", json={"maps": ["sat-math", "algebra-1"]}).json()
    assert not r["auto"] and [m["id"] for m in r["maps"]] == ["sat-math", "algebra-1"]
    assert client.put("/api/students/Ana/maps", json={"maps": ["nope"]}).status_code == 400
    # saving the student form doesn't drop the map fields
    client.put("/api/roster/student", json={"student": {"name": "Ana", "subject": "Algebra I"}, "originalName": "Ana"})
    s = client.get("/api/roster").json()["students"][0]
    assert s["maps"] == ["sat-math", "algebra-1"] and s["covered"] == [first[0]["id"]]
    assert client.delete("/api/maps/custom/algebra-1").status_code == 400


def _lesson(ws, map_id, folder, tid, slug, sources="Holt-A1 §7-4"):
    f = ws / "database" / map_id / folder / f"{tid}_{slug}.txt"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"{tid} — Title\nSub\n[settings keep: off, nameline: off]\n"
                 f'[meta id: {tid}, map: {map_id}, sources: {sources}, standards: "SAT S6, TEKS A.10E"]\n\n'
                 "Section 1. **Key ideas**\nText.\n")
    return f


def test_lesson_database_lookup(ws):
    # no database (an old workspace): nothing breaks, nothing found
    shutil.rmtree(ws / "database")
    assert maps.lesson_for(ws, "A1.9.4") is None
    roster.upsert_student(ws, {"name": "Jo", "subject": "Algebra I"})
    a = _lesson(ws, "algebra-1", "09-factoring-polynomials", "A1.9.4", "factoring-ax2-bx-c")
    _lesson(ws, "algebra-1", "09-factoring-polynomials", "A1.9.3", "factoring-x2-bx-c")
    (ws / "database" / "algebra-1" / "book.json").write_text("{}")   # not a lesson
    (ws / "database" / "tools").mkdir()
    (ws / "database" / "tools" / "A1.9.4_notes.txt").write_text("x")   # not in a unit folder
    maps._LESSON_INDEX.clear()
    assert maps.lesson_for(ws, "A1.9.4") == "database/algebra-1/09-factoring-polynomials/A1.9.4_factoring-ax2-bx-c.txt"
    assert maps.lesson_meta(a)["standards"] == "SAT S6, TEKS A.10E"   # quoted value keeps its comma
    cat = maps.load(ws)
    assert maps.topic_info(cat, "A1.9.4")["lesson"].endswith("A1.9.4_factoring-ax2-bx-c.txt")
    script = ws / ".claude/skills/subject-maps/scripts/maplib.py"
    run = lambda *x: subprocess.run([sys.executable, str(script), *x], cwd=ws, capture_output=True, text=True)  # noqa: E731
    out = run("lesson", "A1.9.4", "Holt-A1 §7-3: Factoring x^2 + bx + c").stdout
    assert "A1.9.4_factoring-ax2-bx-c.txt" in out and "A1.9.3_factoring-x2-bx-c.txt" in out
    assert "sources: Holt-A1 §7-4" in out
    assert "lesson: database/algebra-1/09-factoring-polynomials/A1.9.4" in run("topic", "A1.9.4").stdout
    assert run("cover", "Jo", "A1.9.3").returncode == 0
    book = run("book", "Jo").stdout
    assert f"1/{len(cat.maps['algebra-1'].topic_ids())} lessons covered" in book
    assert "✓ A1.9.3" in book and "· A1.9.4" in book and "(no lesson)" in book
    todo = run("book", "Jo", "--todo").stdout
    assert "A1.9.3" not in todo and "A1.9.4" in todo


def test_shipped_lesson_database(ws):
    """Every topic on every default map has its lesson, named by its ID, and each book's
    table of contents points at real files."""
    cat = maps.load(ws)
    idx = maps.lesson_index(ws)
    default_topics = {t for m in cat.maps.values() if m.kind == "default" for t in m.topic_ids()}
    assert len(default_topics) >= 590
    assert sorted(default_topics - set(idx)) == []          # a new map topic needs its lesson
    assert sorted(set(idx) - set(cat.topics)) == []         # and no lesson is for a topic that's gone
    books = sorted((ws / "database").glob("*/book.json"))
    assert len(books) >= 9
    for bj in books:
        for u in json.loads(bj.read_text())["units"]:
            for t in u["topics"]:
                assert (ws / "database" / t["file"]).is_file(), t["file"]
    m = maps.lesson_meta(idx["A1.9.4"])
    assert m["id"] == "A1.9.4" and m["map"] == "algebra-1" and "Holt-A1 §7-4" in m["sources"]
    # the Students page and the Maps page see each topic's lesson
    roster.upsert_student(ws, {"name": "Jo", "subject": "Algebra I", "covered": ["A1.1.1"]})
    prog = maps.progress(cat, roster.load(ws)["students"][-1])[0]
    first = prog["units"][0]["topics"][0]
    assert first["covered"] and first["lesson"] is True
    assert maps.map_view(cat, "physics-1")["units"][0]["topics"][0]["lesson"].startswith("database/physics-1/")


def test_sync_replaces_the_database(ws):
    lesson = ws / maps.lesson_for(ws, "A1.9.4")
    shipped = lesson.read_text()
    lesson.write_text("edited by hand")
    stray = ws / "database" / "algebra-1" / "99-old" / "A1.99.1_old.txt"
    stray.parent.mkdir(parents=True)
    stray.write_text("x")
    before = maps.lesson_index(ws)
    workspace.sync_managed(ws)
    assert lesson.read_text() == shipped and not stray.exists()
    assert not (ws / ".tutor" / "database.new").exists()
    after = maps.lesson_index(ws)
    assert after is not before and set(after) == set(before)   # the index notices the new folder


@pytest.mark.skipif(not shutil.which("pdflatex"), reason="needs pdflatex")
def test_lesson_pdf_api(client):
    r = client.get("/api/lessons/A1.9.4/pdf")
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf" and r.content[:4] == b"%PDF"
    cached = list((client.ws / ".tutor" / "lessons").glob("A1.9.4-*.pdf"))
    assert len(cached) == 1
    assert client.get("/api/lessons/A1.9.4/pdf").content == r.content     # served from the cache
    assert client.get("/api/lessons/ZZ.1.1/pdf").status_code == 404
    topic = client.get("/api/students/Ana/maps").json()["maps"][0]["units"][0]["topics"][0]
    assert topic["lesson"] is True
    assert client.get("/api/maps/algebra-1").json()["units"][0]["topics"][0]["lesson"].startswith("database/")
