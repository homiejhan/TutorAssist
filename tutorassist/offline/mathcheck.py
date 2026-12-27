"""Reads worksheet math ($…$ LaTeX) into sympy, and checks answers with it.

Nothing here evaluates text as code: ``expr()`` is a small parser that knows the notation
lessons and worksheets use and refuses the rest (``NotMath``). ``agree()`` compares two
expressions; ``verify()`` checks a stated answer against its problem.
"""
from __future__ import annotations

import random
import re
from functools import lru_cache

import sympy as sp

x_ = sp.Symbol("x")


class NotMath(ValueError):
    """Notation this parser doesn't know."""


_FUN = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "sec": sp.sec, "csc": sp.csc, "cot": sp.cot, "ln": sp.log, "exp": sp.exp,
        "arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan, "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh}
_INV = {"sin": sp.asin, "cos": sp.acos, "tan": sp.atan, "sec": sp.asec, "csc": sp.acsc, "cot": sp.acot}
_TOK = re.compile(r"\s*(?:(\d+(?:\{?,\}?\d{3})*(?:\.\d+)?|\.\d+)|\\([A-Za-z]+)|\\([{}|%$])|([A-Za-z])|([-+*/^_(){}\[\]|=<>,!°'·×÷−]))")
_GREEK = ("alpha", "beta", "theta", "phi", "varphi", "omega", "lambda", "mu", "rho", "sigma", "tau", "gamma", "delta")
_SKIP = ("left", "right", "displaystyle", "tfrac", "limits", "quad", "qquad", "bigl", "bigr", "big", "Big", "bigg", "mathrm", "operatorname")


def _tokens(s: str) -> list[str]:
    s = re.sub(r"\\[,;:!> ]|~|\\\\$", " ", s.strip().strip("$"))
    s = re.sub(r"\^\\circ|\^\{\\circ\}|\\degree", "°", s)
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac").replace("\\cfrac", "\\frac")
    out, i = [], 0
    while i < len(s):
        if s[i:].strip() == "":
            break
        m = _TOK.match(s, i)
        if not m:
            raise NotMath(s[i: i + 12])
        i = m.end()
        n, cmd, esc, letter, op = m.groups()
        if n:
            out.append("#" + re.sub(r"[{},]", "", n))
        elif cmd:
            if cmd not in _SKIP:
                out.append("\\" + cmd)
        elif esc:
            out.append({"{": "(", "}": ")", "|": "|", "%": "%", "$": ""}[esc] or "")
        elif letter:
            out.append(letter)
        else:
            out.append({"·": "\\cdot", "×": "\\times", "÷": "\\div", "−": "-"}.get(op, op))
    return [t for t in out if t]


class _P:
    def __init__(self, toks: list[str], imag: bool):
        self.t, self.i, self.imag, self.bars = toks, 0, imag, 0

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def eat(self, want=None):
        v = self.peek()
        if v is None or want is not None and v != want:
            raise NotMath(f"expected {want or 'more'}")
        self.i += 1
        return v

    def sum(self):
        v = self.product()
        while self.peek() in ("+", "-"):
            op = self.eat()
            w = self.product()
            v = v + w if op == "+" else v - w
        return v

    def product(self):
        neg = False
        while self.peek() in ("-", "+"):
            neg ^= self.eat() == "-"
        v = self.power()
        while True:
            p = self.peek()
            if p in ("\\cdot", "\\times", "*"):
                self.eat()
                v = v * self.signed()
            elif p in ("\\div", "/"):
                self.eat()
                v = v / self.signed()
            elif p is not None and self.starts(p):
                v = v * self.power()
            else:
                return -v if neg else v

    def signed(self):
        neg = False
        while self.peek() in ("-", "+"):
            neg ^= self.eat() == "-"
        v = self.power()
        return -v if neg else v

    def starts(self, p):
        if p == "|":
            return self.bars == 0
        return p[0] == "#" or p[0].isalpha() or p in ("(", "[", "{") or p[0] == "\\" and p[1:] in (*_FUN, *_GREEK, "frac", "sqrt", "pi", "log", "infty")

    def group(self):
        if self.peek() == "{":
            self.eat()
            v = self.sum()
            self.eat("}")
            return v
        p = self.peek()
        if p and p[0] == "#" and "." not in p:  # \frac12, x^23, \log_4 \frac{1}{64}: one digit, unless in braces
            if len(p) > 2:
                self.t[self.i] = "#" + p[2:]
            else:
                self.eat()
            return sp.Integer(p[1])
        return self.atom()

    def power(self):
        v = self.atom()
        while True:
            p = self.peek()
            if p == "^":
                self.eat()
                e = self.group() if self.peek() != "-" else -(self.eat() and self.group())
                v = v ** e
            elif p == "°":
                self.eat()
                v = v * sp.pi / 180
            elif p == "%":
                self.eat()
                v = v / 100
            elif p == "!":
                self.eat()
                v = sp.factorial(v)
            else:
                return v

    def atom(self):
        p = self.eat()
        if p[0] == "#":
            v = sp.Rational(p[1:])
            if self.peek() == "\\frac" and v.is_integer:  # 2\frac{1}{3}: a mixed number
                k = self.i
                self.eat()
                a, b = self.group(), self.group()
                if a.is_Integer and b.is_Integer and 0 < a < b:
                    return v + a / b
                self.i = k
            return v
        if p in ("(", "[", "{"):
            v = self.sum()
            self.eat({"(": ")", "[": "]", "{": "}"}[p])
            return v
        if p == "|":
            self.bars += 1
            v = self.sum()
            self.eat("|")
            self.bars -= 1
            return sp.Abs(v)
        if p == "e":
            return sp.E
        if p == "i" and self.imag:
            return sp.I
        if p[0].isalpha():
            name = p
            if self.peek() == "_":
                self.eat()
                name += "_" + self.label()
            return sp.Symbol(name)
        c = p[1:] if p[0] == "\\" else ""
        if c == "frac":
            a = self.group()
            return a / self.group()
        if c == "sqrt":
            n = sp.Integer(2)
            if self.peek() == "[":
                self.eat()
                n = self.sum()
                self.eat("]")
            a = self.group()
            return sp.real_root(a, n) if n.is_Integer and n % 2 and a.is_number else sp.cbrt(a) if n == 3 else a ** (1 / n)
        if c == "pi":
            return sp.pi
        if c == "infty":
            return sp.oo
        if c in _GREEK:
            return sp.Symbol(c)
        if c == "log":
            b = sp.Integer(10)
            if self.peek() == "_":
                self.eat()
                b = self.group()
            return self.applied(lambda a: sp.log(a, b))
        if c in _FUN:
            f = _FUN[c]
            if self.peek() == "^":
                self.eat()
                e = self.group() if self.peek() != "-" else -(self.eat() and self.group())
                if e == -1 and c in _INV:
                    return self.applied(_INV[c])
                return self.applied(f) ** e
            return self.applied(f)
        raise NotMath(p)

    def label(self):
        if self.peek() == "{":
            self.eat()
            s = ""
            while self.peek() not in ("}", None):
                s += self.eat().lstrip("#")
            self.eat("}")
            return s
        return self.eat().lstrip("#")

    def applied(self, f):
        """\\sin 3x, \\ln(x+1), \\sin\\frac{\\pi}{6}: the argument runs through what multiplies."""
        if self.peek() in ("(", "[", "|"):
            v = self.power() if self.peek() == "|" else self.atom()
            if self.peek() == "°":
                self.eat()
                v = v * sp.pi / 180
            return f(v)
        neg = self.peek() == "-" and bool(self.eat())
        v = self.power()
        while (p := self.peek()) is not None and (p[0] == "#" or p[0].isalpha() or p in ("\\pi", "\\frac", "\\sqrt") or p[0] == "\\" and p[1:] in _GREEK):
            v = v * self.power()
        return f(-v if neg else v)


@lru_cache(maxsize=4096)
def expr(s: str, imag: bool = False):
    """One expression. Raises NotMath."""
    p = _P(_tokens(s), imag)
    try:
        v = p.sum()
    except (IndexError, TypeError, ZeroDivisionError, RecursionError) as e:
        raise NotMath(str(e)) from e
    if p.i != len(p.t):
        raise NotMath("".join(p.t[p.i:])[:20])
    return v


_REL = re.compile(r"\\leq?(?![a-z])|\\geq?(?![a-z])|\\neq?(?![a-z])|\\lt(?![a-z])|\\gt(?![a-z])|≤|≥|≠|[=<>]")
_REL_NAME = {"\\le": "<=", "\\leq": "<=", "≤": "<=", "\\ge": ">=", "\\geq": ">=", "≥": ">=", "\\ne": "!=", "\\neq": "!=", "≠": "!=",
             "\\lt": "<", "<": "<", "\\gt": ">", ">": ">", "=": "="}


def chain(s: str, imag: bool = False) -> tuple[list, list[str]]:
    """'a = b = c' → ([a, b, c], ['=', '='])"""
    s = s.strip().strip("$")
    rel = [_REL_NAME[m.group(0)] for m in _REL.finditer(s)]
    return [expr(p, imag) for p in _REL.split(s)], rel


# --------------------------------------------------------------------------- comparing
_rng = random.Random(7)


def agree(a, b, *, tries: int = 6) -> bool:
    """Are two expressions the same? By value at several points, then exactly if those can't tell."""
    try:
        d = sp.sympify(a) - sp.sympify(b)
    except (TypeError, sp.SympifyError):
        return False
    if d == 0:
        return True
    if d.has(sp.oo, sp.zoo, sp.nan):
        return a == b
    syms = sorted(d.free_symbols, key=str)
    good = 0
    for k in range(tries * 5 if syms else 1):
        pt = {s: sp.Rational(_rng.randint(3, 97), _rng.choice((7, 11, 13))) * (1 if k % 2 == 0 else -1) for s in syms}
        try:
            v = sp.N(d.subs(pt), 30)
            sz = max(1, abs(sp.N(sp.sympify(a).subs(pt), 30)))
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if not v.is_number or v.has(sp.nan, sp.zoo, sp.oo):
            continue
        try:
            if abs(sp.re(v)) > sz * sp.Float("1e-18") or abs(sp.im(v)) > sz * sp.Float("1e-18"):
                return False
        except TypeError:  # something in it has no value there
            continue
        good += 1
        if good >= tries:
            return True
    return good >= 1 if syms else good == 1


def near(a, b, rel: float = 0.006) -> bool:
    """The same number up to rounding (for answers given to a few digits)."""
    try:
        u, v = complex(sp.N(a)), complex(sp.N(b))
    except (TypeError, ValueError):
        return False
    return abs(u - v) <= max(abs(u), abs(v), 1e-9) * rel or abs(u - v) < 0.0051


def holds(rel: str, l, r) -> bool:
    d = sp.N(l - r)
    if not d.is_real:
        return False
    eps = 1e-12
    return {"=": abs(d) < eps, "!=": abs(d) > eps, "<": d < 0, ">": d > 0, "<=": d <= eps, ">=": d >= -eps}[rel]


def math_in(text: str) -> list[str]:
    """Every $…$ and $$…$$ in worksheet text, in order."""
    t = text.replace(r"\$", "\x00")
    return [m.group(1) or m.group(2) for m in re.finditer(r"\$\$(.+?)\$\$|\$([^$]+)\$", t, re.S)]


# --------------------------------------------------------------------------- checking a stated result
def _solutions(rel: str, var: sp.Symbol, lo=-60, hi=60):
    """Real solutions of an equation in one unknown, or None when sympy can't list them all."""
    sides, ops = chain(rel)
    if ops != ["="]:
        raise NotMath("not one equation")
    f = sides[0] - sides[1]
    if f.free_symbols != {var}:
        raise NotMath("not in one unknown")
    if f.has(sp.sin, sp.cos, sp.tan, sp.sec, sp.csc, sp.cot):
        return None  # endless solutions: the interval matters, so leave these to a second solve
    v = sp.Symbol(var.name, real=True)
    got = sp.solveset(f.subs(var, v), v, sp.S.Reals)
    return got if isinstance(got, (sp.FiniteSet, sp.sets.sets.EmptySet)) or got == sp.S.Reals else None


def verify(kind: str, given: str, result: str, var: str = "x", lo: str = "", hi: str = "") -> bool | None:
    """Is ``result`` right for ``given``? None: this can't be settled exactly here."""
    try:
        x = sp.Symbol(var.strip("$\\ ") or "x")
        none = re.search(r"no (?:real )?solution|\\varnothing|\\emptyset", result, re.I)
        if kind == "solve":
            sols = _solutions(given, x)
            if sols is None:
                return None
            if none:
                return sols == sp.S.EmptySet
            if not isinstance(sols, sp.FiniteSet):
                return None
            said = [sp.sympify(p[-1]) for s in re.split(r",|\bor\b|\band\b|\\text\{\s*(?:or|and)\s*\}|;", re.sub(r"^\s*\\?\{(.*?)\\?\}\s*$", r"\1", result.strip("$ "))) if s.strip(" $") for p in [chain(s)[0]]]
            return len(said) == len(sols) and all(any(agree(a, b) for b in sols) for a in said)
        if kind == "inequality":
            sides, ops = chain(given)
            v = sp.Symbol(x.name, real=True)
            want = sp.S.Reals
            for a, o, b in zip(sides, ops, sides[1:]):
                rel = {"<": sp.Lt, ">": sp.Gt, "<=": sp.Le, ">=": sp.Ge}[o](a.subs(x, v), b.subs(x, v))
                want &= rel.as_set() if rel not in (sp.true, sp.false) else sp.S.Reals if rel == sp.true else sp.S.EmptySet
            from .grading import _set, elements
            got = _set(elements(result))
            return None if got is None else bool(sp.simplify(got) == want)
        if kind == "inverse":  # f then g gives back what went in
            f, g = chain(given)[0][-1], chain(result)[0][-1]
            g = g.subs(next(iter(g.free_symbols)), x) if len(g.free_symbols) == 1 else g
            real = lambda e: e.replace(lambda p: p.is_Pow and p.exp.is_Rational and p.exp.q > 1 and p.exp.q % 2,  # noqa: E731
                                       lambda p: (sp.sign(p.base) * sp.Abs(p.base) ** sp.Rational(1, p.exp.q)) ** p.exp.p)  # ∛-8 is -2 here
            f, g = real(f), real(g)
            m = re.match(r"\s*\\?(ge|le|geq|leq|<|>)\s*(-?\d+)", lo)
            a, way = (sp.Integer(m.group(2)), -1 if m.group(1) in ("le", "leq", "<") else 1) if m else (sp.Integer(1), 1)
            at = [a + way * sp.Rational(3, 2), a + way * sp.Rational(7, 3)]
            if not m:  # no domain given, so it must hold everywhere: x² alone has no inverse
                at += [sp.Rational(n, 7) for n in (-65, -31, -17, -4, 3, 40)]
            seen = 0
            for t in at:  # back from f(t) to t, wherever f has a value
                y = sp.N(f.subs(x, t))
                if y.is_real and y.is_finite:
                    if not abs(sp.N(g.subs(x, f.subs(x, t)) - t)) < 1e-9:
                        return False
                    seen += 1
            return True if seen >= 2 else None
        if kind == "simplify":
            return agree(expr(given), expr(result.split("=")[-1]))
        if kind == "derivative":
            return agree(sp.diff(chain(given)[0][-1], x), chain(result)[0][-1])
        if kind == "integral":
            return agree(chain(given)[0][-1], sp.diff(chain(result)[0][-1], x))
        if kind == "definite":
            v = sp.integrate(expr(given), (x, expr(lo), expr(hi)))
            return None if v.has(sp.Integral) else agree(v, expr(result)) or near(v, expr(result)) and "." in result
        if kind == "limit":
            to = {"\\infty": sp.oo, "-\\infty": -sp.oo}.get(lo.replace(" ", ""), None)
            v = sp.limit(expr(given), x, to if to is not None else expr(lo))
            return None if v.has(sp.Limit) else agree(v, expr(result)) if v.is_finite else None
        if kind == "compute":
            v, r = expr(given), expr(result)
            return agree(v, r) or "." in result and near(v, r)
    except (NotMath, TypeError, ValueError, KeyError, ZeroDivisionError, NotImplementedError, AttributeError, RecursionError):
        return None
    return None
