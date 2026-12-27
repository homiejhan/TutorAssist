from sympy import (symbols, sin, cos, tan, cot, sec, csc, pi, sqrt, Rational as R,
                   simplify, trigsimp, solve, atan, acot, asin, asec, nsimplify, N)
x, u = symbols('x u')

def same(e1, e2):
    # identity check: symbolic simplification plus numeric spot checks away from poles
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(x, p))) < 1e-10 for p in pts)

def six(angle):
    return dict(sin=sin(angle), cos=cos(angle), tan=tan(angle), csc=csc(angle), sec=sec(angle), cot=cot(angle))

def eq(a, b):
    return simplify(a - b) == 0

# Example A: cot u = 2, cos u < 0 -> Quadrant III angle with cot 2: u = pi + acot(2)
uA = pi + acot(2)
v = six(uA)
print("A", cos(uA).evalf() < 0, eq(v['cot'], 2), eq(v['csc'], -sqrt(5)), eq(v['sin'], -sqrt(5)/5),
      eq(v['cos'], -2*sqrt(5)/5), eq(v['tan'], R(1, 2)), eq(v['sec'], -sqrt(5)/2))
# Example B
print("B", same(tan(x)**2*csc(x)**2 - tan(x)**2, 1), eq((tan(pi/3)**2*csc(pi/3)**2 - tan(pi/3)**2), 1))
# Example C
eC = cos(x)/(1 - sin(x)) - tan(x)
print("C", same(eC, sec(x)), eq(eC.subs(x, pi/6), 2*sqrt(3)/3), eq(sec(pi/6), 2*sqrt(3)/3))
# Example D
eD = cos(-x)*tan(pi/2 - x)/csc(-x)
print("D", same(eD, -cos(x)**2), eq(eD.subs(x, pi/4), R(-1, 2)))
# Vocabulary/Key idea identities (spot-check the full lists)
ids = [(sin(x)**2 + cos(x)**2, 1), (1 + tan(x)**2, sec(x)**2), (1 + cot(x)**2, csc(x)**2),
       (sin(-x), -sin(x)), (cos(-x), cos(x)), (tan(-x), -tan(x)), (csc(-x), -csc(x)), (sec(-x), sec(x)), (cot(-x), -cot(x)),
       (sin(pi/2 - x), cos(x)), (cos(pi/2 - x), sin(x)), (tan(pi/2 - x), cot(x)), (cot(pi/2 - x), tan(x)),
       (sec(pi/2 - x), csc(x)), (csc(pi/2 - x), sec(x))]
print("identities", all(same(a, b) for a, b in ids))

# Practice
# (a) sin = 2/3, QII -> theta = pi - asin(2/3)
t = pi - asin(R(2, 3)); v = six(t)
print("(a)", eq(v['sin'], R(2, 3)), eq(v['cos'], -sqrt(5)/3), eq(v['tan'], -2*sqrt(5)/5), eq(v['csc'], R(3, 2)),
      eq(v['sec'], -3*sqrt(5)/5), eq(v['cot'], -sqrt(5)/2))
# (b) sec x = 3, sin x < 0 -> QIV: x = -acos(1/3)
from sympy import acos
t = -acos(R(1, 3)); v = six(t)
print("(b)", eq(v['sec'], 3), N(v['sin']) < 0, eq(v['cos'], R(1, 3)), eq(v['sin'], -2*sqrt(2)/3), eq(v['tan'], -2*sqrt(2)),
      eq(v['csc'], -3*sqrt(2)/4), eq(v['cot'], -sqrt(2)/4))
print("(c)", same((1 - cos(x)**2)*(1 + cot(x)**2), 1))
print("(d)", same(sin(x) + sin(x)*cot(x)**2, csc(x)))
print("(e)", same(csc(-x)*sin(pi/2 - x)*tan(-x), 1))
print("(f)", same((sec(x) - cos(x))/tan(x), sin(x)))
eg = 1/(sec(x) + 1) + 1/(sec(x) - 1)
print("(g)", same(eg, 2*cot(x)*csc(x)), eq(eg.subs(x, pi/3), R(4, 3)))
# (h): first and third are identities, second fails at x = 0
print("(h)", same((1 - sin(x))*(1 + sin(x)), cos(x)**2), same(cot(x)**2 - csc(x)**2, -1),
      not same(sec(-x), -sec(x)), sec(0) == 1 and -sec(0) == -1)
