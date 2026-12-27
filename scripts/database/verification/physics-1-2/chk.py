"""Shared helpers for the physics-1-2 check scripts.

Every check compares a value recomputed from the problem statement with the value
printed in the lesson, at 3 significant figures (rel. tolerance 0.5% by default).
Units are carried in the variable names (SI throughout) and printed with each line.
"""
import math

G = 6.67e-11      # N m^2 / kg^2 (AP equation sheet)
g = 9.8           # m/s^2

_results = []


def sf3(x):
    """x rounded to 3 significant figures (round half up, via Decimal of the printed value)."""
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return 0.0
    d = Decimal(repr(float(x)))
    q = Decimal(1).scaleb(int(math.floor(math.log10(abs(x)))) - 2)
    return float(d.quantize(q, rounding=ROUND_HALF_UP))


def chk(label, computed, stated, unit="", rel=1e-9, abs_tol=1e-12):
    ok = math.isclose(computed, stated, rel_tol=rel, abs_tol=abs_tol) or sf3(computed) == sf3(stated)
    _results.append(ok)
    print(f"{ok}  {label}: computed {computed:.6g} {unit} | lesson says {stated} {unit}")
    return ok


def chk_true(label, cond):
    ok = bool(cond)
    _results.append(ok)
    print(f"{ok}  {label}")
    return ok


def summary():
    n = len(_results)
    bad = n - sum(_results)
    print(f"--- {n} checks, {bad} False")
