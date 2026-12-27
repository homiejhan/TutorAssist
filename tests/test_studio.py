"""The app's built-in Worksheet Studio: the agent writes .txt, the app makes the PDFs."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf
import pytest

from tutorassist import studio, workspace
from tutorassist.engine import build_command, RunSpec, translate

pytestmark = pytest.mark.skipif(not shutil.which("pdflatex"), reason="needs pdflatex")
TEMPLATE = Path(__file__).parent.parent / "scripts" / "skill_extras" / "worksheet-studio-pdf" / "guided_template.txt"
EVAL = ("Ana — Eval: Factoring\nAlgebra I · October 16, 2026\n\n"
        "Problem 1. Factor $6x^2 + 9x$.\n\nProblem 2. A hat costs \\$8. What do 3 hats cost?\n\n"
        "Answer Key\n1. $3x(2x + 3)$\n2. \\$24\n")


def text(pdf: Path) -> str:
    return " ".join(page.get_text() for page in pymupdf.open(pdf))


@pytest.fixture()
def ws(tmp_path):
    w = tmp_path / "ws"
    workspace.create(w)
    return w


def write(ws, name, body, date="2026-10-16"):
    p = ws / ".work" / "sources" / date / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body)
    return p


def test_guided_template_builds_with_its_key_and_layout(ws):
    src = write(ws, "Jordan_Guided.txt", TEMPLATE.read_text(), "2026-10-14")
    r = studio.build_source(ws, src)
    assert r.ok, r.message()
    pdf = ws / "material/2026-10-14/Jordan_2026-10-14_Guided.pdf"
    assert pdf.exists() and [o.pdf for o in r.outputs] == ["material/2026-10-14/Jordan_2026-10-14_Guided.pdf"]
    t = text(pdf)
    assert "Key idea" in t and "Now you try" in t and "Answer Key" in t
    assert "Problem 3" in r.outputs[0].layout and "Answer Key" in r.outputs[0].layout
    assert not r.warnings
    # nothing but the PDF lands in material/
    assert sorted(p.name for p in (ws / "material/2026-10-14").iterdir()) == ["Jordan_2026-10-14_Guided.pdf"]


def test_one_eval_source_makes_student_copy_and_answers(ws):
    r = studio.build_source(ws, write(ws, "Ana_Eval.txt", EVAL))
    assert r.ok, r.message()
    student = text(ws / "material/2026-10-16/Ana_2026-10-16_Eval.pdf")
    answers = text(ws / "material/2026-10-16/Ana_2026-10-16_Eval_Answers.pdf")
    assert "Problem 2" in student and "Answer Key" not in student and "$24" not in student
    assert "Answer Key" in answers and "$24" in answers and "What do 3 hats cost" not in answers
    assert "Name:" not in answers
    assert not studio.needs_build(ws, ws / ".work/sources/2026-10-16/Ana_Eval.txt")


def test_build_errors_name_the_line(ws):
    r = studio.build_source(ws, write(ws, "Ana_Homework.txt", "Ana — HW\n\nProblem 1. It costs $5 today.\n\nAnswer Key\n1. 5\n"))
    assert not r.ok and "line 3 has an unmatched $" in r.error
    r = studio.build_source(ws, write(ws, "Ana_Homework.txt", "Ana — HW\n\nProblem 1. Factor $x^2 - 9$.\n"))
    assert not r.ok and "no Answer Key" in r.error
    assert (ws / "material/2026-10-16/Ana_2026-10-16_Homework.pdf").exists()  # the student copy still built
    r = studio.build_source(ws, write(ws, "Ana_Homework.txt", "Ana — HW\n\nProblem 1. $\\frac{1}{2}\\nope{x}$\n\nAnswer Key\n1. 2\n"))
    assert not r.ok and "line 3 uses \\nope" in r.error
    assert not studio.build_source(ws, write(ws, "notes.txt", "x")).ok


def test_hook_builds_sources_and_ignores_everything_else(ws):
    src = write(ws, "Ana_Eval.txt", EVAL)
    def hook(path):
        r = subprocess.run([sys.executable, "-m", "tutorassist.studio.hook"], cwd=ws, capture_output=True, text=True,
                           input=json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Write", "cwd": str(ws),
                                             "tool_input": {"file_path": str(path)}}))
        return r.stdout.strip()
    out = json.loads(hook(src))
    assert "Built Ana_Eval.txt" in out["hookSpecificOutput"]["additionalContext"]
    assert hook(ws / "roster.json") == "" and hook(ws / ".work/scratch/x.txt") == ""
    src.write_text("Ana — Eval\n\nProblem 1. $x\n")
    out = json.loads(hook(src))
    assert out["decision"] == "block" and "unmatched $" in out["reason"]
    ev = translate({"type": "system", "subtype": "hook_response", "hook_event": "PostToolUse", "output": json.dumps(out)})
    assert ev == [{"t": "build", "ok": False, "text": out["reason"]}]


def test_runs_register_the_build_hook(tmp_path):
    cmd = build_command("claude", RunSpec(workspace=tmp_path, prompt="x", system_append="y"))
    settings = json.loads(cmd[cmd.index("--settings") + 1])
    hook = settings["hooks"]["PostToolUse"][0]
    assert hook["matcher"] == "Write|Edit|MultiEdit" and "tutorassist.studio.hook" in hook["hooks"][0]["command"]


def test_hook_report_reaches_the_run_log(ws):
    import time
    from tutorassist.runs import _hook_report
    from tutorassist.studio.hook import save_report
    res = studio.build_source(ws, write(ws, "Ana_Eval.txt", EVAL))
    t0 = time.time() - 1
    save_report(ws, res)
    rep = _hook_report(ws, ".work/sources/2026-10-16/Ana_Eval.txt", t0)
    assert rep["ok"] and rep["text"].startswith("Built Ana_Eval.txt")
    assert _hook_report(ws, ".work/sources/2026-10-16/Ana_Eval.txt", time.time() + 5) is None  # stale


# ------------------------------------------------------------------ 3-D graphs and solids
SOLIDS = r"""Ana — Eval: Volumes
AP Calculus AB · October 16, 2026

Problem 1. Find the area of $R$, then the volume when $R$ is revolved about $y = -1$.
[graph]
x: -1 to 2
y: -1 to 2
y = x
y = x^2
region between y = x and y = x^2 for 0 <= x <= 1 [label: $R$]
slice at x = 0.5
[/graph]

[solid]
region between y = x and y = x^2 for 0 <= x <= 1 [label: $R$]
revolve about y = -1
slice at x = 0.5
[/solid]

Problem 2. Squares stand on the region under $y = \sqrt{x}$. Find the volume.
[solid]
region under y = sqrt(x) for 0 <= x <= 4
cross sections: squares
slices: 3
[/solid]

[3d]
z = x^2 - y^2 [nomesh]
sphere (0, 0, 0) radius 1 [red]
[/3d]

Answer Key
1. $\frac{1}{6}$ and $\frac{7\pi}{15}$
2. $8$
"""
EXAMPLE_3D = Path(__file__).parent.parent / "scripts" / "skill_extras" / "worksheet-studio-pdf" / "example_3d_calculus.txt"


def test_3d_blocks_build_and_get_previews(ws):
    r = studio.build_source(ws, write(ws, "Ana_Eval.txt", SOLIDS), previews=True)
    assert r.ok, r.message()
    assert not r.warnings
    assert [o.type for o in r.outputs] == ["Eval", "Eval_Answers"]
    assert "Problem 2" in r.outputs[0].layout
    # the questions have 3-D blocks, the key doesn't: previews of the student copy only
    assert r.previews and all("Eval-p" in p and (ws / p).exists() for p in r.previews)
    assert "page previews" in r.message()
    assert "Answer Key" not in text(ws / "material/2026-10-16/Ana_2026-10-16_Eval.pdf")


MIXED = r"""Ana — Homework: Both notations
Precalculus · October 16, 2026

Problem 1. A cone (the skill's notation).
[solid]
cone radius 2 height 4
label height $h$
[/solid]

Problem 2. The same surface in both notations.
[graph3d]
z = x^2 + y^2
[/graph3d]

[graph3d]
surface z = x^2 + y^2
[/graph3d]

Problem 3. Forces on a block.
[diagram]
incline angle 30 base 6
block A on incline at 0.45 [label: $m$]
force on A down length 1.8 label $mg$
[/diagram]

Answer Key
1. $\frac{16\pi}{3}$
2. A paraboloid.
3. $mg\sin 30^\circ$
"""


def test_both_3d_notations_draw_in_one_document(ws):
    r = studio.build_source(ws, write(ws, "Ana_Homework.txt", MIXED), previews=True)
    assert r.ok, r.message()
    assert len(r.previews) == r.outputs[0].pages


@pytest.mark.parametrize("kind, block, mine", [
    ("solid", "region under y = x for 0 <= x <= 1\nrevolve about the x-axis", True),
    ("solid", "cone radius 2 height 4\nlabel height $h$", False),
    ("graph3d", "z = x^2 - y^2", True),
    ("graph3d", "surface z = x^2 - y^2", False),
    ("graph3d", "revolve y = sqrt(x) from 0 to 4 about x-axis", False),
    ("graph3d", "point P (1, 2, 3) [guides]", True),
    ("graph3d", "point P (1, 2, 3) [drop]", False),
    ("graph3d", "vector (1, 2, 3)", True),               # both read it: the app's own wins
    ("graph3d", "grid: off\nvector (1, 2, 3)", False),   # ... unless it asks for the lessons'
    ("solid", "region under y = for 0 <= x <= 1", True),  # broken: whose error to show
    ("solid", "cone radius two", False),
    ("graph3d", "line through (1, 0) dir (1, 2, 3)", False),
])
def test_who_draws_a_3d_block(kind, block, mine):
    from tutorassist.studio import worksheet_gen as wg
    assert wg._x3d().claims(kind, block.split("\n")) is mine


def test_figure_points_need_no_space_before_their_coordinates():
    from tutorassist.studio import worksheet_gen as wg
    spaced = wg.render_figure(["circle O (0, 0) radius 6", "point A (-5.196, 3)", "segment O A"])
    assert wg.render_figure(["circle O(0,0) radius 6", "point A(-5.196,3)", "segment O A"]) == spaced
    # and a number line still takes plain values, fractions and roots
    wg.render_figure(["numberline from -5 to 5", "closed point 3", "open point -2", "point sqrt(2)", "ray from 3 right"])


def test_lessons_keep_the_notation_they_were_checked_in():
    import re
    from tutorassist.studio import worksheet_gen as wg
    base, n = Path(workspace.__file__).parent / "template" / "database", 0
    for f in sorted(base.glob("*/*/*.txt")):
        for m in re.finditer(r"(?ms)^[ \t]*\[(solid|graph3d|3d)\][ \t]*\n(.*?)^[ \t]*\[/", f.read_text()):
            kind = "solid" if m.group(1) == "solid" else "graph3d"
            assert not wg._x3d().claims(kind, m.group(2).splitlines()), f"{f.name}: add `grid: off` to its [{kind}]"
            n += 1
    assert n > 60


def test_bundled_3d_example_builds(ws):
    r = studio.build_source(ws, write(ws, "Ana_Guided.txt", EXAMPLE_3D.read_text()))
    assert r.ok, r.message()
    assert "Problem 5" in r.outputs[0].layout and "Answer Key" in r.outputs[0].layout
    assert (Path(workspace.__file__).parent / "template" / "claude_dir" / "skills" / "worksheet-studio-pdf"
            / "graphs_3d.md").exists()


@pytest.mark.parametrize("block, message", [
    ("[solid]\nregion between y = x and y = x^2 for 0 <= x <= 1\nrevolve about y = 0.5\n[/solid]",
     "crosses the axis of rotation"),
    ("[solid]\nregion between y = x and y = x^2 for 0 <= x <= 1\nrevolve about the x-axis\nslice at y = 0.5\n[/solid]",
     "slices are at x = "),
    ("[solid]\nregion between y = x and y = x^2 for 0 <= x <= 1\ncross sections: squares perpendicular to the y-axis\n[/solid]",
     "functions of y"),
    ("[solid]\nregion under y = 1/x for -1 <= x <= 1\nrevolve about the x-axis\n[/solid]",
     "undefined at x = 0"),
    ("[graph3d]\ncylinder (0, 0, 0) radius 1\n[/graph3d]", "[graph3d] line 'cylinder (0, 0, 0) radius 1'"),
    ("[3d]\nz = x^2 + w\n[/3d]", "unknown name 'w'"),
    ("[graph]\nslice at x = 2\n[/graph]", "put a 'region between ...' line above it"),
    ("[solid]\nregion under y = x for 0 <= x <= 1\nrevolve about the x-axis", "missing its closing"),
])
def test_3d_errors_say_what_to_fix(ws, block, message):
    src = f"Ana — HW\n\nProblem 1. Find it.\n{block}\n\nAnswer Key\n1. 1\n"
    r = studio.build_source(ws, write(ws, "Ana_Homework.txt", src))
    assert not r.ok and message in r.error, r.error


def test_3d_expressions_and_hidden_edges():
    import math
    from tutorassist.studio import figures3d as f3
    from tutorassist.studio import worksheet_gen as wg
    wg._x3d()  # binds figures3d to the generator
    g = f3.compile_vars("min(sqrt(x), 2 - x) + 2y", ("x", "y"))
    assert g(1, 0.5) == 2.0 and g(4, 0) == -2.0 and g(-1, 0) is None
    assert f3.compile_vars("cos t", ("t",))(0) == 1.0
    reg = f3.parse_region("region between x = y^2 and the y-axis for 0 <= y <= 2")
    assert reg["var"] == "y" and f3._region_bounds(reg, 1.5) == (0.0, 2.25)
    lx, ly = f3._region_label_point(f3.parse_region("region under y = sqrt(x) for 0 <= x <= 4"))
    assert 0 < lx < 4 and 0 < ly < math.sqrt(lx)
    # a cylinder seen from its +x end: the far rim's back half is hidden, the near rim is not
    cam = f3._Camera(28, 0, "y")
    body = f3.body_tube((0, 3, 0), (4, 3, 0), 3.0, r_in=1.0)
    tris = [(s[0], s[i], s[i + 1]) for pts in body.all_polys()
            for s in [[cam.proj(p) for p in pts]] for i in range(1, len(s) - 1)]
    xs, ys = [q[0] for t in tris for q in t], [q[1] for t in tris for q in t]
    occ = f3._Occluder(tris, (min(xs), min(ys), max(xs), max(ys)), margin=0.04, eps=0.03)

    def rim(x, deg):
        return cam.proj((x, 3 + 3 * math.cos(math.radians(deg)), 3 * math.sin(math.radians(deg))))
    assert [occ.hidden(rim(0, d)) for d in (0, 90, 180, 270)] == [False, False, False, True]
    assert not any(occ.hidden(rim(4, d)) for d in range(0, 360, 30))
