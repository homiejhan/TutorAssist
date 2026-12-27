"""Endless quick practice with exact answers: "32 operations with negatives", "ten two-step equations".

Each drill makes one problem at a time from a random generator, together with its worked
answer. The arithmetic is done in integers and fractions, so an answer is never rounded or
guessed; tests/test_papers.py solves hundreds of each again with sympy. ``topics`` are the map
topics a drill practices.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from math import gcd, isqrt
from typing import Callable

Pair = tuple[str, str]  # (the part, its answer)


@dataclass(frozen=True)
class Drill:
    id: str
    name: str                      # what a reply calls it
    lead: str                      # the instruction above a group of parts
    words: str                     # regex: how a tutor asks for it
    topics: tuple[str, ...]
    make: Callable[[random.Random, int], Pair]
    cols: int = 3                  # parts per row
    check: str = ""                # how the tests re-check it


# --------------------------------------------------------------------------- writing numbers and terms
def par(v) -> str:
    """A number inside an expression: negatives get parentheses."""
    s = num(v)
    return f"({s})" if s.startswith("-") else s


def num(v) -> str:
    if isinstance(v, Decimal):
        s = format(v.normalize(), "f")
        return "0" if s in ("-0", "0") else s
    if isinstance(v, F):
        if v.denominator == 1:
            return str(v.numerator)
        return f"{'-' if v < 0 else ''}\\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"
    return str(v)


def mixed(v: F) -> str:
    n, r = divmod(abs(v.numerator), v.denominator)
    s = "-" if v < 0 else ""
    return num(v) if n == 0 or r == 0 else f"{s}{n}\\frac{{{r}}}{{{v.denominator}}}"


def poly(cs: list, x: str = "x") -> str:
    """[2, -3, 1] → 2x^2 - 3x + 1"""
    out = ""
    n = len(cs) - 1
    for i, c in enumerate(cs):
        if c == 0:
            continue
        p = n - i
        v = x if p == 1 else f"{x}^{{{p}}}" if p > 9 or p < 0 else f"{x}^{p}" if p else ""
        a = abs(c)
        body = v if a == 1 and v else f"{num(a)}{v}"
        out += (f" {'-' if c < 0 else '+'} " if out else "-" if c < 0 else "") + body
    return out or "0"


def plus(b, *, first: bool = False) -> str:
    """' + 5' / ' - 5' / ''"""
    return "" if b == 0 else f" {'-' if b < 0 else '+'} {num(abs(b))}"


def nz(r: random.Random, a: int, b: int, *no: int) -> int:
    while True:
        v = r.randint(a, b)
        if v and v not in no:
            return v


def m(s: str) -> str:
    return f"${s}$"


def ans(s: str) -> str:
    return f"**Answer:** ${s}$"


# --------------------------------------------------------------------------- numbers
def _int_add(r, lv):
    top = (9, 20, 60)[lv - 1]
    while True:
        a, b, sub = nz(r, -top, top), nz(r, -top, top), r.random() < .5
        if a < 0 or b < 0 or sub and a < b:
            break
    if sub:
        return m(f"{num(a)} - {par(b)}"), m(f"{num(a)} - {par(b)} = {num(a)} {'+' if b < 0 else '-'} {abs(b)} = {a - b}" if b < 0 else f"{a} - {b} = {a - b}")
    return m(f"{num(a)} + {par(b)}"), m(f"{num(a)} + {par(b)} = {a + b}")


def _int_mul(r, lv):
    top = (9, 12, 15)[lv - 1]
    while True:
        a, b = nz(r, -top, top, 1, -1), nz(r, -top, top, 1, -1)
        if a < 0 or b < 0:
            break
    if r.random() < .5:
        return m(f"{par(a)}({num(b)})"), m(f"{par(a)}({num(b)}) = {a * b}")
    return m(f"{num(a * b)} \\div {par(b)}"), m(f"{num(a * b)} \\div {par(b)} = {a}")


def _int_any(r, lv):
    return (_int_add if r.random() < .55 else _int_mul)(r, lv)


def _dec(r, lv, signed):
    p = (1, 2, 2)[lv - 1]
    q = Decimal(10) ** -p
    top = (99, 999, 2500)[lv - 1]
    k = r.random()
    while True:
        a, b = Decimal(r.randint(5, top)) * q, Decimal(r.randint(5, top)) * q
        if a != b and a % 1 and b % 1:
            break
    if signed:
        a, b = a * r.choice((-1, 1, -1)), b * r.choice((-1, 1))
    if k < .35:
        return m(f"{num(a)} + {par(b)}"), m(f"{num(a)} + {par(b)} = {num(a + b)}")
    if k < .7:
        if not signed and a < b:
            a, b = b, a
        return m(f"{num(a)} - {par(b)}"), m(f"{num(a)} - {par(b)} = {num(a - b)}")
    s, t = Decimal(r.randint(2, 48)) / 10, Decimal(r.randint(2, 12)) / r.choice((1, 10))
    if signed:
        s, t = s * r.choice((-1, 1)), t * r.choice((-1, 1))
    if k < .88:
        return m(f"{par(s)}({num(t)})"), m(f"{par(s)}({num(t)}) = {num(s * t)}")
    return m(f"{num(s * t)} \\div {par(t)}"), m(f"{num(s * t)} \\div {par(t)} = {num(s)}")


def _fr(r, lv):
    d = r.choice(((2, 3, 4, 5, 6), (3, 4, 5, 6, 8, 9, 10), (4, 6, 7, 8, 9, 10, 12))[lv - 1])
    while True:
        v = F(r.randint(1, d * (1 if lv < 3 else 2) - 1), d)
        if v.denominator > 1:
            return v


def _frac_add(r, lv, signed=False):
    a, b = _fr(r, lv), _fr(r, lv)
    if signed:
        a, b = a * r.choice((-1, 1, -1)), b * r.choice((-1, 1))
    sub = r.random() < .5
    if sub and not signed and a < b:
        a, b = b, a
    if sub and a == b:
        a += 1
    d = a.denominator * b.denominator // gcd(a.denominator, b.denominator)
    v = a - b if sub else a + b
    x, y = a.numerator * (d // a.denominator), b.numerator * (d // b.denominator)
    op = "-" if sub else "+"
    q = f"{mixed(a) if lv == 3 else num(a)} {op} " + (f"\\left({num(b)}\\right)" if b < 0 else mixed(b) if lv == 3 else num(b))
    step = f"\\frac{{{x} {op} {par(y)}}}{{{d}}}"
    raw = x - y if sub else x + y
    done = f"\\frac{{{raw}}}{{{d}}}" if raw >= 0 else f"-\\frac{{{-raw}}}{{{d}}}"
    tail = "" if done == num(v) else f" = {num(v)}"
    mix = f" = {mixed(v)}" if mixed(v) != num(v) and lv == 3 else ""
    return m(q), m(f"{step} = {done}{tail}{mix}")


def _frac_mul(r, lv, signed=False):
    a, b = _fr(r, lv), _fr(r, lv)
    if signed:
        a, b = a * r.choice((-1, 1)), b * r.choice((-1, 1, -1))
    wrap = lambda v: f"\\left({num(v)}\\right)" if v < 0 else num(v)  # noqa: E731
    if r.random() < .5:
        return m(f"{num(a)} \\cdot {wrap(b)}"), m(f"\\frac{{{par(a.numerator)} \\cdot {par(b.numerator)}}}{{{a.denominator} \\cdot {b.denominator}}} = {num(a * b)}")
    return m(f"{num(a)} \\div {wrap(b)}"), m(f"{num(a)} \\cdot {wrap(1 / b)} = {num(a / b)}")


def _order(r, lv):
    a, b, c, d = r.randint(2, 12), r.randint(2, 9), r.randint(2, 6), r.randint(1, 9)
    k = r.randrange(4 if lv > 1 else 3)
    if k == 0:
        return m(f"{a} + {b} \\cdot {c} - {d}"), m(f"{a} + {b * c} - {d} = {a + b * c - d}")
    if k == 1:
        return m(f"{b}({a} - {d}) + {c}^2"), m(f"{b}({a - d}) + {c * c} = {b * (a - d)} + {c * c} = {b * (a - d) + c * c}")
    if k == 2:
        n = b * c
        return m(f"{n} \\div {b} \\cdot {d} + {a}"), m(f"{c} \\cdot {d} + {a} = {c * d + a}")
    return m(f"-{c}^2 + {b}({num(-a)} + {d})"), m(f"-{c * c} + {b}({d - a}) = -{c * c} {'-' if b * (d - a) < 0 else '+'} {abs(b * (d - a))} = {-c * c + b * (d - a)}")


# --------------------------------------------------------------------------- equations
V = "xxxynmkpt"


def _one_step(r, lv):
    x, v = nz(r, -12, 12), r.choice(V)
    if r.random() < .5:
        b = nz(r, -15, 15)
        return m(f"{v}{plus(b)} = {x + b}"), m(f"{v} = {x + b}{plus(-b)}") + f", so {ans(f'{v} = {x}')}"
    a = nz(r, -9, 9, 1, -1)
    if r.random() < .5:
        return m(f"{poly([a, 0], v)} = {a * x}"), f"Divide both sides by ${a}$. " + ans(f"{v} = {x}")
    q = abs(a)
    return m(f"\\frac{{{v}}}{{{q}}} = {x}"), f"Multiply both sides by ${q}$. " + ans(f"{v} = {q * x}")


def _two_step(r, lv):
    v, a, b = r.choice(V), nz(r, -9, 9, 1, -1), nz(r, -15, 15)
    x = F(nz(r, -12, 12)) if lv < 3 else F(nz(r, -9, 9), r.choice((1, 2)))
    if lv == 1:
        a, b = abs(a), b
    c = a * x + b
    if c.denominator > 1:
        x = F(nz(r, -9, 9))
        c = a * x + b
    return m(f"{poly([a, b], v)} = {num(c)}"), m(f"{poly([a, 0], v)} = {num(c - b)}") + f", so {ans(f'{v} = {num(x)}')}"


def _multi_step(r, lv):
    v, x = r.choice(V), nz(r, -9, 9)
    a, b, c = nz(r, -6, 8, 1, -1), nz(r, -9, 9), nz(r, -6, 6)
    if a + c == 0:
        c += 1 if c != -1 else 2
    rhs = a * (x + b) + c * x
    cv = f" {'-' if c < 0 else '+'} {'' if abs(c) == 1 else abs(c)}{v}"
    if c == 0:
        cv = ""
    return m(f"{a}({v}{plus(b)}){cv} = {rhs}"), \
        m(f"{poly([a, a * b], v)}{cv} = {rhs}") + ", then " + m(f"{poly([a + c, a * b], v)} = {rhs}") + ", then " + m(f"{poly([a + c, 0], v)} = {rhs - a * b}") + f". {ans(f'{v} = {x}')}"


def _both_sides(r, lv):
    v, x = r.choice(V), nz(r, -9, 9)
    a, c = nz(r, -9, 12), nz(r, -9, 12)
    while a == c:
        c = nz(r, -9, 12)
    b = nz(r, -15, 15)
    d = a * x + b - c * x
    return m(f"{poly([a, b], v)} = {poly([c, d], v)}"), m(f"{poly([a - c, 0], v)} = {d - b}") + f", so {ans(f'{v} = {x}')}"


def _ineq(r, lv):
    v, x, a, b = r.choice(V), nz(r, -9, 9), nz(r, -8, 8, 1, -1), nz(r, -12, 12)
    s = r.choice(("<", ">", "\\le", "\\ge"))
    flip = {"<": ">", ">": "<", "\\le": "\\ge", "\\ge": "\\le"}[s] if a < 0 else s
    iv = {"<": f"(-\\infty, {x})", ">": f"({x}, \\infty)", "\\le": f"(-\\infty, {x}]", "\\ge": f"[{x}, \\infty)"}[flip]
    why = f"Divide by ${a}$ and flip the sign. " if a < 0 else ""
    return m(f"{poly([a, b], v)} {s} {a * x + b}"), m(f"{poly([a, 0], v)} {s} {a * x}") + f". {why}{ans(f'{v} {flip} {x}')}, or ${iv}$"


def _like(r, lv):
    v = r.choice("xyab")
    a, b, c, d = nz(r, -9, 9), nz(r, -12, 12), nz(r, -9, 9), nz(r, -12, 12)
    return m(f"{poly([a, b], v)} {'-' if c < 0 else '+'} {poly([abs(c), 0], v)}{plus(d)}"), m(poly([a + c, b + d], v))


def _dist(r, lv):
    v = r.choice("xyab")
    a, b, c, d = nz(r, -8, 8, 1, -1), nz(r, 1, 6), nz(r, -9, 9), nz(r, -9, 9)
    if lv == 1:
        return m(f"{a}({poly([b, c], v)})"), m(poly([a * b, a * c], v))
    return m(f"{a}({poly([b, c], v)}) {'-' if d < 0 else '+'} {poly([abs(d), 0], v)}"), m(f"{poly([a * b, a * c], v)} {'-' if d < 0 else '+'} {poly([abs(d), 0], v)} = {poly([a * b + d, a * c], v)}")


def _evalx(r, lv):
    a, b, c, x = nz(r, -4, 5), nz(r, -7, 7), nz(r, -9, 9), nz(r, -5, 5, 1)
    v = a * x * x + b * x + c
    q = poly([a, b, c])
    return f"${q}$ for $x = {x}$", m(f"{'' if a == 1 else '-' if a == -1 else a}({x})^2 {'-' if b < 0 else '+'} {abs(b)}({x}){plus(c)} = {a * x * x} {'-' if b * x < 0 else '+'} {abs(b * x)}{plus(c)} = {v}")


def _feval(r, lv):
    f, x = r.choice("fgh"), nz(r, -5, 6)
    a, b, c = (0 if lv == 1 else nz(r, -3, 4)), nz(r, -7, 8), nz(r, -9, 9)
    q = poly([a, b, c])
    parts = ([f"{'' if a == 1 else '-' if a == -1 else a}({x})^2"] if a else [])
    return f"${f}(x) = {q}$; find ${f}({x})$", m(f"{f}({x}) = {parts[0] + (' - ' if b < 0 else ' + ') + str(abs(b)) if parts else b}({x}){plus(c)} = {a * x * x + b * x + c}")


def _prop(r, lv):
    v, b, d, k = r.choice(V), r.randint(2, 12), r.randint(2, 12), r.randint(2, 9)
    g = gcd(k, b)
    x = F(k * d, b)
    if x.denominator > 1:
        d = d * b // g
        x = F(k * d, b)
    return m(f"\\frac{{{v}}}{{{d}}} = \\frac{{{k}}}{{{b}}}"), m(f"{b}{v} = {k * d}") + f", so {ans(f'{v} = {num(x)}')}"


def _pct(r, lv):
    p, n = r.choice((5, 10, 15, 20, 25, 30, 35, 40, 45, 60, 75, 80, 120)), r.randint(2, 30) * 20
    return f"${p}\\%$ of ${n}$", m(f"{num(Decimal(p) / 100)} \\cdot {n} = {num(Decimal(p) * n / 100)}")


def _primes(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    return out


def _fact(n):
    ps = _primes(n)
    return " \\cdot ".join(f"{p}^{ps.count(p)}" if ps.count(p) > 1 else str(p) for p in dict.fromkeys(ps))


def _gcf(r, lv):
    g = r.choice((2, 3, 4, 5, 6, 7, 8, 9, 12))
    while True:
        a, b = r.randint(2, 9), r.randint(2, 9)
        if gcd(a, b) == 1:
            return f"${g * a}$ and ${g * b}$", f"${g * a} = {_fact(g * a)}$ and ${g * b} = {_fact(g * b)}$. " + ans(str(g))


def _lcm(r, lv):
    while True:
        a, b = r.randint(4, 18), r.randint(4, 24)
        if a != b and gcd(a, b) > 1 and b % a and a % b:
            return f"${a}$ and ${b}$", f"${a} = {_fact(a)}$ and ${b} = {_fact(b)}$. " + ans(str(a * b // gcd(a, b)))


# --------------------------------------------------------------------------- lines, systems, functions
def _slope(r, lv):
    x1, y1, x2, y2 = nz(r, -8, 8), nz(r, -8, 8), nz(r, -8, 8), nz(r, -8, 8)
    while x1 == x2:
        x2 = nz(r, -8, 8)
    return f"$({x1}, {y1})$ and $({x2}, {y2})$", m(f"m = \\frac{{{y2} - {par(y1)}}}{{{x2} - {par(x1)}}} = \\frac{{{y2 - y1}}}{{{x2 - x1}}}" + ("" if num(F(y2 - y1, x2 - x1)) == f"\\frac{{{y2 - y1}}}{{{x2 - x1}}}" else f" = {num(F(y2 - y1, x2 - x1))}"))


def _line(r, lv):
    a, b = (F(nz(r, -5, 5)) if lv < 3 else F(nz(r, -5, 5), r.choice((2, 3)))), nz(r, -8, 8)
    d = a.denominator
    x1 = d * r.randint(-3, 2)
    x2 = x1 + d * r.randint(1, 3)
    y1, y2 = a * x1 + b, a * x2 + b
    return f"$({x1}, {num(y1)})$ and $({x2}, {num(y2)})$", m(f"m = \\frac{{{num(y2)} - {par(y1)}}}{{{x2} - {par(x1)}}} = {num(a)}") + ", and " + m(f"b = {num(y1)} - {par(a)}({x1}) = {b}") + ". " + ans(f"y = {poly([a, b])}")


def _system(r, lv):
    x, y = nz(r, -6, 6), nz(r, -6, 6)
    while True:
        a, b, c, d = nz(r, -4, 5), nz(r, -4, 5), nz(r, -4, 5), nz(r, -4, 5)
        if a * d - b * c and (lv > 1 or b == -d or a == -c or abs(b) == 1):
            break
    e1, e2 = a * x + b * y, c * x + d * y
    two = lambda p, q: f"{poly([p, 0])} {'-' if q < 0 else '+'} {poly([abs(q), 0], 'y')}"  # noqa: E731
    k = b * d // gcd(b, d)
    s, t = k // b, k // d
    how = f"Multiply the first equation by ${s}$ and the second by ${t}$, then subtract: " if (s, t) != (1, 1) else "Subtract the equations: "
    return m(f"\\begin{{cases}} {two(a, b)} = {e1} \\\\ {two(c, d)} = {e2} \\end{{cases}}"), \
        how + m(f"{poly([s * a - t * c, 0])} = {s * e1 - t * e2}") + f", so $x = {x}$. Substitute back: $y = {y}$. " + ans(f"({x}, {y})")


def _compose(r, lv):
    a, b, c, d = nz(r, -5, 5), nz(r, -7, 7), nz(r, -4, 4, 1), nz(r, -6, 6)
    if lv == 1:
        return f"$f(x) = {poly([a, b])}$ and $g(x) = {poly([c, d])}$; find $f(g(x))$", m(f"f(g(x)) = {'' if a == 1 else '-' if a == -1 else a}({poly([c, d])}){plus(b)} = {poly([a * c, a * d + b])}")
    return f"$f(x) = {poly([1, 0, b])}$ and $g(x) = {poly([c, d])}$; find $f(g(x))$", m(f"f(g(x)) = ({poly([c, d])})^2{plus(b)} = {poly([c * c, 2 * c * d, d * d + b])}")


def _inverse(r, lv):
    a, b = nz(r, -7, 7, 1, -1), nz(r, -9, 9)
    if lv == 1 or r.random() < .5:
        inv = f"\\frac{{x{plus(-b)}}}{{{a}}}" if a > 0 else f"-\\frac{{x{plus(-b)}}}{{{-a}}}"
        return f"$f(x) = {poly([a, b])}$", m(f"x = {poly([a, b], 'y')}") + ", so " + m(f"{poly([a, 0], 'y')} = x{plus(-b)}") + ". " + ans(f"f^{{-1}}(x) = {inv}")
    return f"$f(x) = {'-' if a < 0 else ''}x^3{plus(b)}$", m(f"x = {'-' if a < 0 else ''}y^3{plus(b)}") + ". " + ans(f"f^{{-1}}(x) = \\sqrt[3]{{{f'x{plus(-b)}' if a > 0 else f'{b} - x'}}}")


def _domain(r, lv):
    k = r.randrange(3)
    if k == 0:
        a, x = nz(r, -5, 6), nz(r, -6, 6)
        b = -a * x
        iv = f"[{x}, \\infty)" if a > 0 else f"(-\\infty, {x}]"
        return f"$f(x) = \\sqrt{{{poly([a, b])}}}$", m(f"{poly([a, b])} \\ge 0") + ", so " + m("x " + ("\\ge" if a > 0 else "\\le") + f" {x}") + ". " + ans(iv)
    p, q = sorted((nz(r, -7, 7), nz(r, -7, 7)))
    while p == q:
        p, q = sorted((nz(r, -7, 7), nz(r, -7, 7)))
    if k == 1:
        n = nz(r, -9, 9)
        return f"$f(x) = \\frac{{x{plus(n)}}}{{{poly([1, -p - q, p * q])}}}$", m(f"{poly([1, -p - q, p * q])} = (x{plus(-p)})(x{plus(-q)}) = 0") + f" at $x = {p}$ and $x = {q}$. " + ans(f"(-\\infty, {p}) \\cup ({p}, {q}) \\cup ({q}, \\infty)")
    if p + 0 < q:
        return f"$f(x) = \\frac{{\\sqrt{{x{plus(-p)}}}}}{{x{plus(-q)}}}$", m(f"x \\ge {p}") + " and " + m(f"x \\ne {q}") + ". " + ans(f"[{p}, {q}) \\cup ({q}, \\infty)")


# --------------------------------------------------------------------------- polynomials, radicals, exponents
def _foil(r, lv):
    a, b, c, d = (1, nz(r, -9, 9), 1, nz(r, -9, 9)) if lv == 1 else (nz(r, 1, 4), nz(r, -7, 7), nz(r, 1, 5), nz(r, -7, 7))
    return m(f"({poly([a, b])})({poly([c, d])})"), m(f"{poly([a * c, 0, 0])} {'-' if a * d + b * c < 0 else '+'} {poly([abs(a * d + b * c), 0]) if a * d + b * c else '0'}{plus(b * d)}" if a * d + b * c else poly([a * c, 0, b * d]))


def _pairs(b, c):
    return f"Two numbers that multiply to ${c}$ and add to ${b}$"


def _fac1(r, lv):
    p, q = nz(r, -10, 10), nz(r, -10, 10)
    while p + q == 0:
        q = nz(r, -10, 10)
    return m(poly([1, p + q, p * q])), f"{_pairs(p + q, p * q)}: ${p}$ and ${q}$. " + ans(f"(x{plus(p)})^2" if p == q else f"(x{plus(p)})(x{plus(q)})")


def _fac2(r, lv):
    while True:
        a, c = r.choice((2, 3, 5)), r.choice((1, 1, 2, 3))
        p, q = nz(r, -7, 7), nz(r, -7, 7)
        if gcd(a, p) == 1 and gcd(c, q) == 1 and a * q + c * p and (a, p) != (c, q):
            break
    A, B, C = a * c, a * q + c * p, p * q
    return m(poly([A, B, C])), f"{_pairs(B, A * C)}: ${a * q}$ and ${c * p}$. " + ans(f"({poly([a, p])})({poly([c, q])})")


def _facsq(r, lv):
    a, b = r.randint(1, 5 if lv > 1 else 1), r.randint(2, 15)
    while gcd(a, b) > 1:
        b = r.randint(2, 15)
    return m(poly([a * a, 0, -b * b])), m(f"{f'({a}x)' if a > 1 else 'x'}^2 - {b}^2") + ". " + ans(f"({poly([a, b])})({poly([a, -b])})")


def _quadfac(r, lv):
    if lv == 1:
        p, q = nz(r, -9, 9), nz(r, -9, 9)
        while p + q == 0 or p == q:
            q = nz(r, -9, 9)
        return m(f"{poly([1, p + q, p * q])} = 0"), m(f"(x{plus(p)})(x{plus(q)}) = 0") + ". " + ans(f"x = {-p}") + f" or $x = {-q}$"
    a, p, q = r.choice((2, 3)), nz(r, -7, 7), nz(r, -7, 7)
    while gcd(a, p) > 1 or a * q + p == 0:
        p, q = nz(r, -7, 7), nz(r, -7, 7)
    return m(f"{poly([a, a * q + p, p * q])} = 0"), m(f"({poly([a, p])})(x{plus(q)}) = 0") + ". " + ans(f"x = {num(F(-p, a))}") + f" or $x = {-q}$"


def _root(n: int) -> tuple[int, int]:
    """√n = a√b"""
    a = 1
    for k in range(isqrt(n), 1, -1):
        if n % (k * k) == 0:
            a = k
            break
    return a, n // (a * a)


def _rt(a: int, b: int) -> str:
    return str(a) if b == 1 else f"{'' if a == 1 else a}\\sqrt{{{b}}}"


def _quadform(r, lv):
    while True:
        a, b, c = r.choice((1, 1, 2, 3)), nz(r, -9, 9), nz(r, -7, 7)
        D = b * b - 4 * a * c
        if D > 0 and _root(D)[1] > 1 and gcd(gcd(a, b), c) == 1:
            break
    k, n = _root(D)
    g = gcd(gcd(b, k), 2 * a)
    B, K, A = -b // g, k // g, 2 * a // g
    top = f"{B} \\pm {_rt(K, n)}"
    return m(f"{poly([a, b, c])} = 0"), m(f"x = \\frac{{{-b} \\pm \\sqrt{{{par(b)}^2 - 4({a})({c})}}}}{{2({a})}} = \\frac{{{-b} \\pm \\sqrt{{{D}}}}}{{{2 * a}}}") + ". " + ans("x = " + (top if A == 1 else f"\\frac{{{top}}}{{{A}}}"))


def _expo(r, lv):
    v, a, b, k = r.choice("xyab"), r.randint(2, 9), r.randint(2, 9), r.randrange(4)
    c, d = r.randint(2, 6), r.randint(2, 5)
    if k == 0:
        return m(f"({c}{v}^{a})({d}{v}^{b})"), m(f"{c * d}{v}^{{{a + b}}}")
    if k == 1:
        while a == b:
            b = r.randint(2, 9)
        e = a - b
        res = f"{c}{v}^{{{e}}}" if e > 1 else f"{c}{v}" if e == 1 else f"\\frac{{{c}}}{{{v if e == -1 else f'{v}^{{{-e}}}'}}}"
        return m(f"\\frac{{{c * d}{v}^{a}}}{{{d}{v}^{b}}}"), m(f"{c}{v}^{{{a} - {b}}} = {res}")
    if k == 2:
        e = r.randint(2, 3)
        return m(f"({c}{v}^{a})^{e}"), m(f"{c}^{e} {v}^{{{a} \\cdot {e}}} = {c ** e}{v}^{{{a * e}}}")
    return m(f"{c}{v}^{{-{a}}}"), m(f"\\frac{{{c}}}{{{v}^{a}}}")


def _radical(r, lv):
    s = r.choice((2, 3, 5, 6, 7, 10, 11))
    a, b = r.randint(2, 7), r.randint(2, 7)
    if lv == 1 or r.random() < .5:
        return m(f"\\sqrt{{{a * a * s}}}"), m(f"\\sqrt{{{a * a} \\cdot {s}}} = {_rt(a, s)}")
    op = r.choice((1, -1))
    if a == b and op < 0:
        b += 1
    return m(f"\\sqrt{{{a * a * s}}} {'+' if op > 0 else '-'} \\sqrt{{{b * b * s}}}"), m(f"{_rt(a, s)} {'+' if op > 0 else '-'} {_rt(b, s)} = {'-' if a + op * b < 0 else ''}{_rt(abs(a + op * b), s)}")


def _radeq(r, lv):
    a, b, k = r.choice((1, 1, 2, 3)), r.randint(-12, 15), r.randint(2, 9)
    while (k * k - b) % a or b == 0:
        b = r.randint(-12, 15)
    x = (k * k - b) // a
    c = nz(r, -5, 5) if lv > 1 else 0
    return m(f"\\sqrt{{{poly([a, b])}}}{plus(c)} = {k + c}"), m(f"\\sqrt{{{poly([a, b])}}} = {k}") + ", so " + m(f"{poly([a, b])} = {k * k}") + ". " + ans(f"x = {x}") + f". Check: $\\sqrt{{{k * k}}} = {k}$ ✓"


def _complex(r, lv):
    a, b, c, d = (nz(r, -7, 7) for _ in range(4))
    z = lambda p, q: (f"{p} {'-' if q < 0 else '+'} {'' if abs(q) == 1 else abs(q)}i" if p and q else f"{'-' if q == -1 else '' if q == 1 else q}i" if q else str(p))  # noqa: E731
    k = r.randrange(3)
    if k == 0:
        return m(f"({z(a, b)}) + ({z(c, d)})"), m(z(a + c, b + d))
    if k == 1:
        return m(f"({z(a, b)}) - ({z(c, d)})"), m(z(a - c, b - d))
    return m(f"({z(a, b)})({z(c, d)})"), m(f"{a * c} {'-' if a * d + b * c < 0 else '+'} {abs(a * d + b * c)}i {'-' if b * d < 0 else '+'} {abs(b * d)}i^2 = {z(a * c - b * d, a * d + b * c)}")


# --------------------------------------------------------------------------- trigonometry
def pi(v: F) -> str:
    n, d = v.numerator, v.denominator
    if n == 0:
        return "0"
    top = ("-" if n < 0 else "") + ("" if abs(n) == 1 else str(abs(n))) + "\\pi"
    return top if d == 1 else f"{'-' if n < 0 else ''}\\frac{{{'' if abs(n) == 1 else abs(n)}\\pi}}{{{d}}}"


_SP = [30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360]


def _deg2rad(r, lv):
    d = r.choice(_SP) if lv == 1 else r.choice([x for x in range(-345, 740, 15) if x and x % 180])
    return m(f"{d}°"), m(f"{d} \\cdot \\frac{{\\pi}}{{180}} = {pi(F(d, 180))}")


def _rad2deg(r, lv):
    d = r.choice(_SP) if lv == 1 else r.choice([x for x in range(-330, 740, 15) if x and x % 180])
    f = F(d, 180)
    return m(pi(f)), m(f"{pi(f)} \\cdot \\frac{{180°}}{{\\pi}} = {d}°")


_COS = {0: "1", 30: "\\frac{\\sqrt{3}}{2}", 45: "\\frac{\\sqrt{2}}{2}", 60: "\\frac{1}{2}", 90: "0"}
_TAN = {0: "0", 30: "\\frac{\\sqrt{3}}{3}", 45: "1", 60: "\\sqrt{3}"}


def exact(fn: str, d: int) -> str | None:
    """sin / cos / tan of a multiple of 30° or 45°."""
    if fn == "sin":
        return exact("cos", 90 - d)
    d %= 360
    ref = d if d <= 90 else 180 - d if d <= 180 else d - 180 if d <= 270 else 360 - d
    neg = 90 < d < 270 if fn == "cos" else 90 < d < 180 or 270 < d < 360
    if fn == "tan" and ref == 90:
        return None
    v = (_COS if fn == "cos" else _TAN)[ref]
    return f"-{v}" if neg and v != "0" else v


def _trig(r, lv):
    fn = r.choice(("sin", "cos") if lv == 1 else ("sin", "cos", "tan"))
    d = r.choice([x for x in _SP if fn != "tan" or x % 180 != 90])
    if lv == 3:
        d = r.choice((d - 360, d + 360))
    a = f"{d}°" if lv == 1 and r.random() < .5 else pi(F(d, 180))
    e = d % 360
    ref = e if e <= 90 else 180 - e if e <= 180 else e - 180 if e <= 270 else 360 - e
    q = "I" if 0 < e < 90 else "II" if 90 < e < 180 else "III" if 180 < e < 270 else "IV" if 270 < e < 360 else ""
    why = f"Quadrant {q}, reference angle ${ref}°$. " if q else "On an axis of the unit circle. "
    arg = f" {a}" if a.startswith("\\frac") or a.endswith("°") and d > 0 or a == "\\pi" else f"\\left({a}\\right)"
    return m(f"\\{fn}{arg}"), why + ans(exact(fn, d) or "")


def _polar(r, lv):
    k, d = nz(r, 1, 6) * 2 * (r.choice((1, -1)) if lv == 3 else 1), r.choice([x for x in _SP if x != 360])
    def part(fn):  # noqa: E306
        c = exact(fn, d)
        neg, c = c.startswith("-"), c.lstrip("-")
        s = -1 if neg else 1
        if c in ("0", "1"):
            return str(s * k * int(c))
        if c == "\\frac{1}{2}":
            return str(s * k // 2)
        root = "3" if "3" in c else "2"
        h = s * k // 2
        return f"{'-' if h == -1 else '' if h == 1 else h}\\sqrt{{{root}}}"
    x, y = part("cos"), part("sin")
    a = pi(F(d, 180))
    return m(f"\\left({k}, {a}\\right)"), m(f"x = {k}\\cos {a} = {x}") + ", " + m(f"y = {k}\\sin {a} = {y}") + ". " + ans(f"({x}, {y})")


# --------------------------------------------------------------------------- sequences, matrices, logs
def _arsum(r, lv):
    a, d, n = nz(r, -9, 12), nz(r, -6, 8), r.randint(8, 25)
    L = a + (n - 1) * d
    return f"the sum of the first ${n}$ terms of ${a}, {a + d}, {a + 2 * d}, \\ldots$", m(f"a_{{{n}}} = {a} + {n - 1}({d}) = {L}") + ". " + m(f"S_{{{n}}} = \\frac{{{n}}}{{2}}({a} + {par(L)}) = {num(F(n * (a + L), 2))}")


def _geosum(r, lv):
    a, q, n = nz(r, 1, 6), r.choice((2, 3, -2, 4)), r.randint(4, 7)
    s = F(a * (1 - q ** n), 1 - q)
    return f"the sum of the first ${n}$ terms of ${a}, {a * q}, {a * q * q}, \\ldots$", m(f"S_{n} = \\frac{{{a}(1 - {par(q)}^{n})}}{{1 - {par(q)}}} = {num(s)}")


def _geoinf(r, lv):
    q = F(r.choice((1, 2, 3, -1, -2)), r.choice((3, 4, 5)))
    while abs(q) >= 1:
        q = F(r.choice((1, 2, -1)), r.choice((3, 4, 5)))
    a = nz(r, 1, 9) * q.denominator ** 2
    return f"${a} {'-' if q < 0 else '+'} {num(abs(a * q))} + {num(a * q * q)} {'-' if q < 0 else '+'} \\cdots$", m(f"r = {num(q)}") + ", so it converges. " + m(f"S = \\frac{{{a}}}{{1 - {par(q)}}} = {num(a / (1 - q))}")


def _mat(rows):
    return "\\begin{bmatrix} " + " \\\\ ".join(" & ".join(map(str, x)) for x in rows) + " \\end{bmatrix}"


def _matadd(r, lv):
    A, B = [[r.randint(-9, 9) for _ in range(2)] for _ in range(2)], [[r.randint(-9, 9) for _ in range(2)] for _ in range(2)]
    s = r.choice((1, -1))
    return m(f"{_mat(A)} {'+' if s > 0 else '-'} {_mat(B)}"), m(_mat([[A[i][j] + s * B[i][j] for j in range(2)] for i in range(2)]))


def _matmul(r, lv):
    A, B = [[r.randint(-4, 5) for _ in range(2)] for _ in range(2)], [[r.randint(-4, 5) for _ in range(2)] for _ in range(2)]
    step = [[" + ".join(f"({A[i][k]})({B[k][j]})" for k in range(2)) for j in range(2)] for i in range(2)]
    return m(f"{_mat(A)}{_mat(B)}"), m(f"{_mat(step)} = {_mat([[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)])}")


def _det(r, lv):
    a, b, c, d = (r.randint(-8, 9) for _ in range(4))
    return m(f"\\begin{{vmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{vmatrix}}"), m(f"({a})({d}) - ({b})({c}) = {a * d - b * c}")


def _log(r, lv):
    b, k = r.choice((2, 3, 4, 5, 10)), r.randint(1, 4) * (r.choice((1, -1)) if lv > 1 else 1)
    v = F(b) ** k
    B = "" if b == 10 else f"_{b}"
    return m(f"\\log{B} {num(v)}"), m(f"{b}^{{{k}}} = {num(v)}") + ". " + ans(str(k))


# --------------------------------------------------------------------------- calculus
def _limit(r, lv):
    a, b = nz(r, -6, 6), nz(r, -7, 7)
    while a == b:
        b = nz(r, -7, 7)
    return m(f"\\lim_{{x \\to {a}}} \\frac{{{poly([1, -a - b, a * b])}}}{{x{plus(-a)}}}"), m(f"\\frac{{(x{plus(-a)})(x{plus(-b)})}}{{x{plus(-a)}}} = x{plus(-b)}") + f" for $x \\ne {a}$. " + ans(str(a - b))


def _dpoly(r, lv):
    n = r.randint(2, 4)
    cs = [nz(r, -6, 7)] + [r.randint(-7, 8) for _ in range(n)]
    return m(f"f(x) = {poly(cs)}"), ans(f"f'(x) = {poly([c * (n - i) for i, c in enumerate(cs[:-1])])}")


def _dchain(r, lv):
    a, b, n = nz(r, 2, 6), nz(r, -7, 7), r.randint(3, 6)
    if r.random() < .5:
        return m(f"y = ({poly([a, b])})^{n}"), m(f"y' = {n}({poly([a, b])})^{{{n - 1}}} \\cdot {a}") + ". " + ans(f"y' = {n * a}({poly([a, b])})^{{{n - 1}}}")
    return m(f"y = ({poly([a, 0, b])})^{n}"), m(f"y' = {n}({poly([a, 0, b])})^{{{n - 1}}} \\cdot {2 * a}x") + ". " + ans(f"y' = {2 * a * n}x({poly([a, 0, b])})^{{{n - 1}}}")


def _dother(r, lv):
    a, b = nz(r, 2, 7), nz(r, 2, 6)
    c = "" if b == 1 else b
    k = r.randrange(4)
    if k == 0:
        return m(f"y = {c}\\sin {a}x"), ans(f"y' = {a * b}\\cos {a}x")
    if k == 1:
        return m(f"y = {c}\\cos {a}x"), ans(f"y' = -{a * b}\\sin {a}x")
    if k == 2:
        return m(f"y = {c}e^{{{a}x}}"), ans(f"y' = {a * b}e^{{{a}x}}")
    return m(f"y = x^{b}\\ln x"), m(f"y' = {b}x^{{{b - 1}}}\\ln x + x^{b} \\cdot \\frac{{1}}{{x}}") + ". " + ans(f"y' = {f'x^{{{b - 1}}}' if b > 2 else 'x'}({b}\\ln x + 1)")


def _anti(cs: list) -> list:
    n = len(cs)
    return [F(c, n - i) for i, c in enumerate(cs)] + [F(0)]


def _ipoly(r, lv):
    n = r.randint(1, 3)
    cs = [nz(r, -6, 9)] + [r.randint(-8, 8) for _ in range(n)]
    return m(f"\\int \\left({poly(cs)}\\right) dx"), ans(f"{poly(_anti(cs))} + C")


def _idef(r, lv):
    n = r.randint(1, 2)
    cs = [nz(r, -4, 6)] + [r.randint(-6, 6) for _ in range(n)]
    a = r.randint(-2, 1)
    b = a + r.randint(1, 3)
    P = _anti(cs)
    at = lambda x: sum(c * F(x) ** (len(P) - 1 - i) for i, c in enumerate(P))  # noqa: E731
    return m(f"\\int_{{{a}}}^{{{b}}} \\left({poly(cs)}\\right) dx"), m(f"\\left[{poly(P)}\\right]_{{{a}}}^{{{b}}} = {num(at(b))} - {par(at(a))} = {num(at(b) - at(a))}")


def _pfrac(r, lv):
    p, q = nz(r, -6, 6), nz(r, -6, 6)
    while p == q:
        q = nz(r, -6, 6)
    A, B = nz(r, -5, 6), nz(r, -5, 6)
    top = poly([A + B, -A * q - B * p])
    if A + B == 0 and A * q + B * p == 0:
        return _pfrac(r, lv)
    t = lambda k, s, first: (("-" if k < 0 else "") if first else (" - " if k < 0 else " + ")) + f"\\frac{{{abs(k)}}}{{x{plus(-s)}}}"  # noqa: E731
    return m(f"\\frac{{{top}}}{{(x{plus(-p)})(x{plus(-q)})}}"), f"At $x = {p}$: $A = {A}$. At $x = {q}$: $B = {B}$. " + ans(t(A, p, True) + t(B, q, False))


NEG = r"(?:negatives?|integers?|signed|positives?)"
DRILLS: list[Drill] = [
    Drill("int-mix", "operations with negatives", "Compute.", rf"(?:{NEG}\b.*\b(?:operations?|arithmetic|numbers?)|(?:operations?|arithmetic|quick|basic)\b.*\b{NEG}|{NEG}|arithmetic|two[- ]number|quick (?:operations?|math|questions?))", ("PA.7.4", "PA.7.3", "PA.7.2"), _int_any, 4),
    Drill("int-add", "adding and subtracting integers", "Compute.", rf"add\w*(?: and|/| ?&)? ?subtract\w*.*{NEG}|{NEG}.*add\w*(?: and|/)? ?subtract\w*|subtract\w* negatives?", ("PA.7.2", "PA.7.3"), _int_add, 4),
    Drill("int-mul", "multiplying and dividing integers", "Compute.", rf"multipl\w*(?: and|/)? ?divi\w*.*{NEG}|{NEG}.*multipl\w*(?: and|/)? ?divi\w*", ("PA.7.4",), _int_mul, 4),
    Drill("dec-signed", "decimals with negatives", "Compute.", rf"decimals?.*{NEG}|{NEG}.*decimals?", ("PA.7.6",), lambda r, lv: _dec(r, lv, True), 3),
    Drill("dec", "decimal operations", "Compute.", r"decimals?", ("PA.4.2", "PA.4.3"), lambda r, lv: _dec(r, lv, False), 3),
    Drill("frac-signed", "fractions with negatives", "Compute. Write the answer in lowest terms.", rf"fractions?.*{NEG}|{NEG}.*fractions?", ("PA.7.6",), lambda r, lv: (_frac_add if r.random() < .5 else _frac_mul)(r, lv, True), 3),
    Drill("frac-add", "adding and subtracting fractions", "Add or subtract. Write the answer in lowest terms.", r"add\w*(?: and|/)? ?(?:subtract\w*)?.*fractions?|fractions?.*(?:addition|subtract\w*)", ("PA.3.4", "PA.3.5"), _frac_add, 3),
    Drill("frac-mul", "multiplying and dividing fractions", "Multiply or divide. Write the answer in lowest terms.", r"(?:multipl\w*|divi\w*).*fractions?|fractions?.*(?:multipl\w*|division)", ("PA.3.6", "PA.3.7"), _frac_mul, 3),
    Drill("frac", "fraction operations", "Compute. Write the answer in lowest terms.", r"fractions?", (), lambda r, lv: (_frac_add if r.random() < .5 else _frac_mul)(r, lv), 3),
    Drill("order", "order of operations", "Evaluate.", r"order of operations|pemdas", ("PA.1.5",), _order, 3),
    Drill("gcf", "greatest common factor", "Find the greatest common factor.", r"\bgcfs?\b|greatest common factors?", ("PA.2.3",), _gcf, 4),
    Drill("lcm", "least common multiple", "Find the least common multiple.", r"\blcms?\b|least common multiples?", ("PA.2.4",), _lcm, 4),
    Drill("percent", "percent of a number", "Find each amount.", r"percents? of|percents?", ("PA.6.2",), _pct, 4),
    Drill("one-step", "one-step equations", "Solve.", r"one[- ]step equations?", ("PA.9.1", "PA.9.2"), _one_step, 3),
    Drill("two-step", "two-step equations", "Solve.", r"two[- ]step equations?|(?:finding|find|solving for|solve for|finding the value of) (?:an? |the )?(?:unknown )?variables?|(?:the )?value of (?:an? |the )?variables?|unknown variables?|ax ?[+-] ?b ?= ?c|basic equations?|linear equations? in one variable", ("PA.9.3",), _two_step, 3),
    Drill("multi-step", "multi-step equations", "Solve.", r"multi[- ]step equations?", ("A1.2.1",), _multi_step, 2),
    Drill("both-sides", "variables on both sides", "Solve.", r"variables? on both sides|both sides", ("A1.2.2",), _both_sides, 2),
    Drill("inequality", "linear inequalities", "Solve. Give the solution in interval notation too.", r"(?:linear |two[- ]step )?inequalit(?:y|ies)(?! (?:and|with) absolute)", ("PA.9.6", "A1.3.2"), _ineq, 2),
    Drill("like-terms", "combining like terms", "Simplify.", r"like terms", ("PA.8.5",), _like, 3),
    Drill("distribute", "the distributive property", "Expand and simplify.", r"distribut\w+", ("PA.8.4", "A1.1.4"), _dist, 3),
    Drill("evaluate", "evaluating expressions", "Evaluate.", r"evaluat\w+ (?:algebraic )?expressions?|plug(?:ging)? in|substitut\w+ values?", ("PA.8.2",), _evalx, 2),
    Drill("function-values", "function values", "Evaluate.", r"evaluat\w+ functions?|function (?:values?|evaluation|notation)", ("A1.4.3",), _feval, 2),
    Drill("proportion", "proportions", "Solve the proportion.", r"proportions?", ("PA.5.3", "A1.2.6"), _prop, 4),
    Drill("slope", "slope from two points", "Find the slope of the line through the two points.", r"slopes?(?: formula| (?:from|of|between|given) .*)?$", ("A1.5.4",), _slope, 3),
    Drill("line", "the line through two points", "Write the equation of the line through the two points in slope-intercept form.", r"equations? of (?:a |the )?lines?|line through", ("A1.5.6",), _line, 2),
    Drill("system", "systems of equations", "Solve the system.", r"systems?(?: of (?:linear )?equations?)?$", ("A1.6.3",), _system, 2),
    Drill("exponents", "exponent rules", "Simplify. Write the answer with positive exponents.", r"exponent (?:rules?|properties|laws?)|(?:rules?|properties|laws?) of exponents?", ("A1.7.2", "A1.7.3"), _expo, 4),
    Drill("foil", "multiplying binomials", "Multiply.", r"foil|multipl\w+ (?:binomials?|polynomials?)", ("A1.8.4",), _foil, 3),
    Drill("factor-monic", "factoring x² + bx + c", "Factor.", r"factor\w*(?: (?:quadratics?|trinomials?))?(?:.*leading coefficient.*(?:1|one))?$", ("A1.9.3",), _fac1, 3),
    Drill("factor-lead", "factoring ax² + bx + c", "Factor.", r"factor\w*.*ax|harder factoring|factor\w* .*(?:leading coefficients? (?:other|not|greater|bigger))", ("A1.9.4",), _fac2, 3),
    Drill("factor-squares", "difference of squares", "Factor.", r"differences? of (?:two )?squares?", ("A1.9.5",), _facsq, 3),
    Drill("quadratic-factoring", "quadratics by factoring", "Solve by factoring.", r"(?:solv\w+ )?quadratics?(?: equations?)?(?: by factoring)?$", ("A1.12.2",), _quadfac, 3),
    Drill("quadratic-formula", "the quadratic formula", "Solve with the quadratic formula. Give exact answers.", r"quadratic formula", ("A1.12.5",), _quadform, 2),
    Drill("radicals", "simplifying radicals", "Simplify.", r"simplify\w* (?:radicals?|square roots?)|radical expressions?", ("A1.10.1", "A1.10.2"), _radical, 4),
    Drill("radical-equations", "radical equations", "Solve. Check your answer.", r"radical equations?|solv\w+ radicals?", ("A1.10.4", "A2.5.7"), _radeq, 2),
    Drill("composition", "composition of functions", "Find the composition.", r"compositions?(?: of functions?)?|composite functions?", ("A2.5.4",), _compose, 2),
    Drill("inverse", "inverse functions", "Find the inverse.", r"inverses?(?: (?:of )?functions?)?$", ("A2.5.5",), _inverse, 2),
    Drill("domain", "finding domains", "Find the domain. Write it in interval notation.", r"domains?(?: of .*)?$", (), _domain, 2),
    Drill("complex", "complex numbers", "Simplify. Write the answer in the form $a + bi$.", r"complex numbers?|imaginary (?:numbers?)", ("A2.3.4",), _complex, 3),
    Drill("log", "evaluating logarithms", "Evaluate without a calculator.", r"evaluat\w+ log\w*|basic log\w*", ("A2.6.3",), _log, 4),
    Drill("degrees-to-radians", "degrees to radians", "Convert to radians.", r"degrees?[- ]to[- ]radians?|convert\w* (?:from )?degrees?", ("PC.4.2",), _deg2rad, 4),
    Drill("radians-to-degrees", "radians to degrees", "Convert to degrees.", r"radians?[- ]to[- ]degrees?|convert\w* (?:from )?radians?", ("PC.4.2",), _rad2deg, 4),
    Drill("unit-circle", "exact values on the unit circle", "Find the exact value.", r"unit[- ]circle|(?:sin|sine|cos|cosine)(?: and| or|/|, )*(?:cos|cosine|sin|sine|tan)?.*(?:values?|radians?|degrees?|angles?)|exact (?:trig )?values?", ("PC.4.3",), _trig, 4),
    Drill("polar-to-rectangular", "polar to rectangular coordinates", "Convert the polar point to rectangular coordinates.", r"polar[- ]to[- ]rectangular|(?:convert\w* )?polar (?:coordinates?|points?)|rectangular coordinates?", ("PC.7.1",), _polar, 3),
    Drill("arithmetic-series", "arithmetic series", "Find:", r"arithmetic (?:series|sums?)", ("A2.9.3",), _arsum, 2),
    Drill("geometric-series", "finite geometric series", "Find:", r"(?:finite )?geometric (?:series|sums?)$", ("A2.9.4",), _geosum, 2),
    Drill("infinite-geometric", "infinite geometric series", "Find the sum.", r"(?:infinite|convergent) geometric(?: series)?", ("A2.9.5",), _geoinf, 2),
    Drill("matrix-add", "adding and subtracting matrices", "Compute.", r"(?:add\w*|subtract\w*).*matri\w+|matri\w+ (?:addition|subtraction)", ("A2.2.3",), _matadd, 2),
    Drill("matrix-multiply", "multiplying matrices", "Multiply.", r"multipl\w*.*matri\w+|matri\w+ multiplication", ("A2.2.4",), _matmul, 2),
    Drill("determinant", "determinants", "Evaluate the determinant.", r"determinants?", ("A2.2.6",), _det, 4),
    Drill("partial-fractions", "partial fractions with linear factors", "Find the partial fraction decomposition.", r"partial fractions?.*linear|linear factors?(?: only)?", ("PC.10.1",), _pfrac, 2),
    Drill("limits", "limits by factoring", "Find the limit.", r"limits?(?: by factoring)?$", ("CA.1.4",), _limit, 3),
    Drill("power-rule", "derivatives of polynomials", "Differentiate.", r"power rule|derivatives? of polynomials?|basic derivatives?", ("CA.2.6",), _dpoly, 2),
    Drill("chain-rule", "the chain rule", "Differentiate.", r"chain rule", ("CA.3.1",), _dchain, 2),
    Drill("derivatives", "derivatives", "Differentiate.", r"(?:various )?derivatives?$|differentiation$", (), lambda r, lv: r.choice((_dpoly, _dchain, _dother))(r, lv), 2),
    Drill("integrals", "antiderivatives of polynomials", "Find the indefinite integral.", r"(?:basic )?(?:anti[- ]?derivatives?|indefinite integrals?)$", ("CA.6.8",), _ipoly, 2),
    Drill("definite-integrals", "definite integrals", "Evaluate.", r"(?:evaluat\w+ )?definite integrals?$", ("CA.6.9",), _idef, 2),
]
BY_ID = {d.id: d for d in DRILLS}


def named(phrase: str) -> Drill | None:
    """The drill a phrase asks for; the longest match wins, so "decimals with negatives" isn't "negatives"."""
    p = re.sub(r"\s+", " ", phrase.lower().replace("’", "'")).strip(" .,:;")
    best: tuple[int, Drill] | None = None
    for d in DRILLS:
        m_ = re.search(rf"(?<![a-z])(?:{d.words})(?![a-z])", p)
        n = len(m_.group(0)) + (100 if d.id in ("dec-signed", "frac-signed", "int-add", "int-mul") else 0) if m_ else 0
        if m_ and (best is None or n > best[0]):
            best = (n, d)
    return best[1] if best else None


_LOOSE = (r"\b(?:operations?|arithmetic|rules?|expressions?|functions?|values?|methods?|basic|practice|mixed|using|with|without|and|or|the|a|an|of|on|in|for|to|by|two|numbers?|digits?|quick|simple|easy|hard|"
          r"questions?|problems?|solving|solve|solves|finding|find|finds|evaluating|given|form|format|equations?|conversions?|coordinates?|involving|positive|negative|both|general|given|based|exact|from|conversion|series|"
          r"addition|subtraction|multiplication|division|adding|subtracting|multiplying|dividing|sine|cosine|sin|cos|tan|degrees?|radians?|unknown|variables?|integers?|decimals?|fractions?|only|rectangular|points?)\b")


def exactly(phrase: str) -> Drill | None:
    """``named``, but only when the phrase says nothing the drill leaves out ("partial fractions" isn't "fractions")."""
    d = named(phrase)
    if not d:
        return None
    p = re.sub(r"\s+", " ", phrase.lower().replace("’", "'"))
    left = re.sub(rf"(?<![a-z])(?:{d.words})(?![a-z])", " ", p, count=1)
    return d if len(re.sub(rf"{_LOOSE}|[^a-z]", "", left)) <= 2 else None


def for_topic(tid: str) -> list[Drill]:
    return [d for d in DRILLS if tid in d.topics]


def take(d: Drill, n: int, rng: random.Random, level: int = 2, used: set[str] | None = None) -> list[Pair]:
    """n different problems, none in ``used``."""
    seen = set(used or ())
    out: list[Pair] = []
    for _ in range(n * 40):
        if len(out) >= n:
            break
        p = d.make(rng, level)
        if p and p[0] not in seen:
            seen.add(p[0])
            out.append(p)
    return out
