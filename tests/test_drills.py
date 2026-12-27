"""Every drill's answers, worked again independently with sympy."""
import random
import re

import pytest
import sympy as sp

from tutorassist.offline import drills
from tutorassist.offline.mathcheck import agree, chain, expr, math_in

x = sp.Symbol("x")
N = 60


def answer(key: str) -> str:
    """What the key ends on: its **Answer:**, or the last thing in its last chain of equals signs."""
    m = re.search(r"\*\*Answer:\*\* \$(.+?)\$(?: or \$(.+?)\$)?", key)
    if m:
        return m.group(1) + (f" ;; {m.group(2)}" if m.group(2) else "")
    return re.split(r"(?<!\\)=", math_in(key)[-1])[-1].strip()


def steps_agree(key: str, imag=False):
    """Every 'a = b = c' of plain numbers or like expressions in the key is true."""
    for t in math_in(key):
        if "begin" in t or "\\pm" in t or "\\ne" in t or "\\ge" in t or "\\le" in t or "[" in t:
            continue
        vals, rel = chain(t, imag)
        if len(vals) > 2 or not any(v.free_symbols for v in vals):
            if all(r == "=" for r in rel) and not (vals[0].is_Symbol or len(vals) == 2 and vals[0].free_symbols):
                for v in vals[1:]:
                    assert agree(vals[0], v), t


def mats(s):
    return [sp.Matrix([[expr(c) for c in row.split("&")] for row in m.split("\\\\")]) for m in re.findall(r"\\begin\{[bv]matrix\}(.*?)\\end", s)]


def interval(s):
    out = sp.S.EmptySet
    for m in re.finditer(r"([(\[])(.+?), (.+?)([)\]])", s):
        out |= sp.Interval(expr(m[2]), expr(m[3]), m[1] == "(", m[4] == ")")
    return out


def check(d, q, key):
    a = answer(key)
    qm = math_in(q)
    i = d.id
    if i in ("int-mix", "int-add", "int-mul", "dec-signed", "dec", "frac-signed", "frac-add", "frac-mul", "frac", "order", "like-terms",
             "distribute", "exponents", "foil", "radicals", "complex", "log"):
        im = i == "complex"
        assert agree(expr(qm[0], im), expr(a, im))
        steps_agree(key, im)
    elif i in ("one-step", "two-step", "multi-step", "both-sides", "proportion", "radical-equations"):
        (l, r), _ = chain(qm[0])
        [v] = l.free_symbols | r.free_symbols
        (name, val), _ = chain(a)
        assert name == v and sp.solve(sp.Eq(l, r), v) == [val]
    elif i in ("quadratic-factoring", "quadratic-formula"):
        (l, _), _ = chain(qm[0])
        got = set()
        for t in a.split(" ;; "):
            s = t.split("=", 1)[1]
            got |= {sp.nsimplify(expr(s.replace("\\pm", k))) for k in "+-"} if "\\pm" in s else {expr(s)}
        want = set(sp.roots(sp.Poly(l, x)))
        assert len(got) == 2 and all(any(agree(g, w) for w in want) for g in got)
    elif i in ("factor-monic", "factor-lead", "factor-squares"):
        assert agree(expr(qm[0]), expr(a)) and a.startswith("(")
        nums = [int(t) for t in re.findall(r"\$(-?\d+)\$", key)][:4]
        if i != "factor-squares":
            c, b, p, r = nums
            assert p * r == c and p + r == b
    elif i == "inequality":
        ls, [rel] = chain(qm[0])
        [v] = ls[0].free_symbols | ls[1].free_symbols
        iv = interval(math_in(key)[-1])
        for t in range(-30, 31):
            lhs, rhs = ls[0].subs(v, t), ls[1].subs(v, t)
            assert {"<": lhs < rhs, ">": lhs > rhs, "<=": lhs <= rhs, ">=": lhs >= rhs}[rel] == (t in iv)
    elif i in ("evaluate", "function-values"):
        f = expr(qm[0].split("=", 1)[-1])
        at = expr(qm[1].split("=", 1)[1]) if i == "evaluate" else expr(re.search(r"\((-?\d+)\)", qm[1]).group(1))
        assert f.subs(x, at) == expr(a)
    elif i == "percent":
        assert expr(qm[0]) * expr(qm[1]) == expr(a)
    elif i in ("gcf", "lcm"):
        u, v = (int(t) for t in qm)
        assert int(a) == (sp.gcd(u, v) if i == "gcf" else sp.lcm(u, v))
        assert all(agree(*chain(t)[0]) for t in math_in(key)[:2])
    elif i in ("slope", "line"):
        p, q2 = [[expr(c) for c in re.match(r"\((.+), (.+)\)$", t).groups()] for t in qm]
        k = (q2[1] - p[1]) / (q2[0] - p[0])
        steps_agree(key)
        assert expr(a if i == "slope" else a.split("=")[1]).subs(x, 5 if i == "line" else 0) == (k if i == "slope" else p[1] + k * (5 - p[0]))
    elif i == "system":
        eqs = [chain(t)[0] for t in re.search(r"cases\}(.*?)\\end", qm[0]).group(1).split("\\\\")]
        px, py = (int(t) for t in re.match(r"\((-?\d+), (-?\d+)\)", a).groups())
        assert sp.Matrix([[e[0].coeff(x), e[0].coeff(sp.Symbol("y"))] for e in eqs]).det() != 0
        assert all(e[0].subs({x: px, sp.Symbol("y"): py}) == e[1] for e in eqs)
        l, r = chain(math_in(key)[2] if "Multiply" in key else math_in(key)[0])[0]
        assert l.subs(x, px) == r
    elif i == "composition":
        f, g = expr(qm[0].split("=")[1]), expr(qm[1].split("=")[1])
        assert agree(f.subs(x, g), expr(a))
    elif i == "inverse":
        f, inv = expr(qm[0].split("=")[1]), expr(a.split("=")[1])
        for t in (3, 7, 20):
            assert abs(sp.N(inv.subs(x, sp.N(f.subs(x, t))) - t)) < 1e-6
    elif i == "domain":
        f, dom = expr(qm[0].split("=")[1]), interval(a)
        for t in range(-12, 13):
            v = f.subs(x, t)
            assert (v.is_real is True and v.is_finite is True) == (t in dom), t
    elif i in ("degrees-to-radians", "radians-to-degrees", "unit-circle"):
        assert agree(expr(qm[0]), expr(a)) or a.endswith("°") and agree(expr(qm[0]), expr(a))
    elif i == "polar-to-rectangular":
        r, t = (expr(c) for c in re.match(r"\\left\((.+?), (.+)\\right\)", qm[0]).groups())
        px, py = (expr(c) for c in re.match(r"\((.+), (.+)\)", a).groups())
        assert agree(px, r * sp.cos(t)) and agree(py, r * sp.sin(t))
    elif i in ("arithmetic-series", "geometric-series", "infinite-geometric"):
        steps_agree(key)
        if i == "infinite-geometric":
            t = [expr(s) for s in re.findall(r"-?[^-+ ]+", qm[0].replace("+ \\cdots", "").replace("- \\cdots", "").replace(" - ", " -").replace(" + ", " "))][:3]
            q_ = t[1] / t[0]
            assert t[2] == t[0] * q_**2 and abs(q_) < 1 and expr(a) == t[0] / (1 - q_)
        else:
            n = int(qm[0])
            t = [int(s) for s in qm[1].split(",")[:3]]
            terms = [t[0] + k * (t[1] - t[0]) for k in range(n)] if i == "arithmetic-series" else [t[0] * sp.Rational(t[1], t[0]) ** k for k in range(n)]
            assert terms[2] == t[2] and sum(terms) == expr(a)
    elif i == "matrix-add":
        A, B = mats(qm[0])
        assert mats(key)[-1] == (A + B if " + " in qm[0] else A - B)
    elif i == "matrix-multiply":
        A, B = mats(qm[0])
        assert mats(key)[0] == mats(key)[1] == A * B
    elif i == "determinant":
        assert mats(qm[0])[0].det() == expr(a)
    elif i == "partial-fractions":
        assert agree(expr(qm[0]), expr(a))
    elif i == "limits":
        to, f = re.match(r"\\lim_\{x \\to (-?\d+)\} (.+)", qm[0]).groups()
        assert sp.limit(expr(f), x, int(to)) == int(a)
    elif i in ("power-rule", "chain-rule", "derivatives"):
        assert agree(sp.diff(expr(qm[0].split("=")[1]), x), expr(a.split("=")[1]))
    elif i == "integrals":
        f = expr(re.search(r"\\left\((.+)\\right\)", qm[0]).group(1))
        assert agree(sp.diff(expr(a.replace("+ C", "")), x), f)
    elif i == "definite-integrals":
        lo, hi, f = re.match(r"\\int_\{(.+?)\}\^\{(.+?)\} \\left\((.+)\\right\)", qm[0]).groups()
        assert sp.integrate(expr(f), (x, expr(lo), expr(hi))) == expr(a)
    else:
        raise AssertionError(f"no check for {i}")


@pytest.mark.parametrize("d", drills.DRILLS, ids=lambda d: d.id)
def test_answers(d):
    rng = random.Random(d.id)
    for lv in (1, 2, 3):
        got = drills.take(d, N, rng, lv)
        assert len(got) >= min(N, 12) and len({q for q, _ in got}) == len(got)
        for q, key in got:
            try:
                check(d, q, key)
            except AssertionError as e:
                raise AssertionError(f"level {lv}: {q} → {key}\n{e}") from e
            assert "--" not in q and "+ -" not in q and not re.search(r"(?<!\d)1[a-z]", q)


@pytest.mark.parametrize("words, want", [
    ("operations with negatives", "int-mix"), ("quick operations using negatives and decimals", "dec-signed"), ("arithmetic integer questions", "int-mix"),
    ("two number arithmetic", "int-mix"), ("addition and subtraction involving negative integers", "int-add"), ("inverses", "inverse"), ("compositions", "composition"),
    ("degree-to-radian conversions", "degrees-to-radians"), ("polar to rectangular coordinate conversion", "polar-to-rectangular"), ("fractions", "frac"),
    ("finding an unknown variable", "two-step"), ("convergent geometric series", "infinite-geometric"), ("matrix multiplication", "matrix-multiply"),
    ("transformations", None), ("ellipses", None)])
def test_named(words, want):
    d = drills.named(words)
    assert (d.id if d else None) == want
