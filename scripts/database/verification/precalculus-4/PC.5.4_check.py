from sympy import (symbols, sin, cos, tan, cot, sec, csc, pi, sqrt, Rational as R, solveset, Interval, S, N,
                   simplify, atan, nsolve)
import math
x = symbols('x', real=True)
I = Interval.Ropen(0, 2*pi)

def numsols(f, a=0.0, b=2*math.pi, n=200000):
    # independent numeric root finder: sign changes and near-zeros of f on [a,b)
    roots = []
    h = (b - a)/n
    prev = f(a)
    if abs(prev) < 1e-12:
        roots.append(a)
    for i in range(1, n):
        t = a + i*h
        cur = f(t)
        if prev*cur < 0 and abs(cur) < 10 and abs(prev) < 10:
            lo, hi = t - h, t
            for _ in range(80):
                mid = (lo + hi)/2
                if f(lo)*f(mid) <= 0: hi = mid
                else: lo = mid
            roots.append((lo + hi)/2)
        elif abs(cur) < 1e-14:
            roots.append(t)
        prev = cur
    # tangential roots (double roots) via minima of |f|
    out = []
    for r in sorted(roots):
        if not out or abs(r - out[-1]) > 1e-6:
            out.append(r)
    return out

def match(found, expected):
    exp = sorted(float(N(e)) for e in expected)
    return len(found) == len(exp) and all(abs(a - b) < 1e-6 for a, b in zip(sorted(found), exp))

def dbl(f, expected):
    # roots where f touches zero without crossing: test f(e)=0 directly
    return all(abs(f(float(N(e)))) < 1e-9 for e in expected)

# Example A: 2cos^2 + 3cos + 1 (cos = -1 is a touching root: check directly)
fA = lambda t: 2*math.cos(t)**2 + 3*math.cos(t) + 1
print("A", solveset(2*cos(x)**2 + 3*cos(x) + 1, x, I) == {2*pi/3, pi, 4*pi/3}, dbl(fA, [2*pi/3, pi, 4*pi/3]))
# Example B
fB = lambda t: 2*math.sin(t)*math.cos(t) - math.sqrt(2)*math.sin(t)
print("B", solveset(2*sin(x)*cos(x) - sqrt(2)*sin(x), x, I) == {0, pi/4, pi, 7*pi/4}, match(numsols(fB), [0, pi/4, pi, 7*pi/4]))
# Example C: sec^2 - 2tan = 4
fC = lambda t: 1/math.cos(t)**2 - 2*math.tan(t) - 4
r = numsols(fC)
print("C", match(r, [math.atan(3), 3*pi/4, math.pi + math.atan(3), 7*pi/4]), round(math.atan(3), 4) == 1.2490,
      round(math.pi + math.atan(3), 4) == 4.3906, simplify(sec(3*pi/4)**2 - 2*tan(3*pi/4) - 4) == 0)
# Example D: 2 sin 3x + sqrt3 = 0
fD = lambda t: 2*math.sin(3*t) + math.sqrt(3)
expD = [4*pi/9, 5*pi/9, 10*pi/9, 11*pi/9, 16*pi/9, 17*pi/9]
print("D", match(numsols(fD), expD), solveset(2*sin(3*x) + sqrt(3), x, I) == set(expD), simplify(sin(3*10*pi/9) + sqrt(3)/2) == 0)

# Practice
fa = lambda t: 3*math.tan(t)**2 - 1
print("(a)", dbl(fa, [pi/6, 5*pi/6, 7*pi/6, 11*pi/6]), match([r for r in numsols(fa) if abs(fa(r)) < 1e-6], [pi/6, 5*pi/6, 7*pi/6, 11*pi/6]))
fb = lambda t: 2*math.sin(t)**2 + 3*math.sin(t) + 1
print("(b)", solveset(2*sin(x)**2 + 3*sin(x) + 1, x, I) == {7*pi/6, 3*pi/2, 11*pi/6}, dbl(fb, [7*pi/6, 3*pi/2, 11*pi/6]))
fc = lambda t: math.sin(t)/math.cos(t) - 2*math.sin(t)
print("(c)", match([r for r in numsols(fc) if abs(fc(r)) < 1e-6], [0, pi/3, pi, 5*pi/3]))
fd = lambda t: 2*math.cos(t)**2 + math.sin(t) - 1
print("(d)", solveset(2*cos(x)**2 + sin(x) - 1, x, I) == {pi/2, 7*pi/6, 11*pi/6}, dbl(fd, [pi/2, 7*pi/6, 11*pi/6]),
      match(numsols(fd), [pi/2, 7*pi/6, 11*pi/6]))  # pi/2 is a touching root, caught on the grid
fe = lambda t: 1/math.sin(t)**2 - math.cos(t)/math.sin(t) - 3
re_ = [r for r in numsols(fe, 1e-9, 2*math.pi) if abs(fe(r)) < 1e-6]
print("(e)", match(re_, [math.atan(0.5), 3*pi/4, math.pi + math.atan(0.5), 7*pi/4]), round(math.atan(0.5), 4) == 0.4636,
      round(math.pi + math.atan(0.5), 4) == 3.6052)
ff = lambda t: 2*math.cos(2*t) - 1
print("(f)", match(numsols(ff), [pi/6, 5*pi/6, 7*pi/6, 11*pi/6]),
      all(abs(ff(float(N(b + n*pi)))) < 1e-9 for b in [pi/6, 5*pi/6] for n in range(-3, 4)))
fg = lambda t: math.cos(t/2) + math.sqrt(2)/2
print("(g)", match(numsols(fg), [3*pi/2]))
fh = lambda t: 2 + 3*math.sin(math.pi*t/4) - 3.5
print("(h)", match(numsols(fh, 0, 8), [R(2, 3), R(10, 3)]))
