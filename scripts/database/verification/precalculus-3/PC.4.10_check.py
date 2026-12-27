"""PC.4.10 checks: exact inverse-trig values (recomputed by searching the range), calculator values, domains/ranges."""
import math
import sympy as sp
pi, R, sqrt = sp.pi, sp.Rational, sp.sqrt
out = []
# independent exact inverse: search the special angles in the range for the one with the given value
special = [k*pi/12 for k in range(-12, 13)]
def inv(f, val, lo, hi, open_=False):
    c = [t for t in special if (lo < t < hi if open_ else lo <= t <= hi) and sp.simplify(f(t) - val) == 0]
    return c[0] if len(c) == 1 else (None if not c else c)
asin = lambda v: inv(sp.sin, v, -pi/2, pi/2)
acos = lambda v: inv(sp.cos, v, 0, pi)
atan = lambda v: inv(sp.tan, v, -pi/2, pi/2, True)
# gold box
out.append(("gold cos(-2pi/3) = -1/2 but acos(-1/2) = 2pi/3", sp.cos(-2*pi/3) == -R(1, 2) and acos(-R(1, 2)) == 2*pi/3 and sp.acos(-R(1, 2)) == 2*pi/3))
# Example A
out.append(("A", asin(sqrt(3)/2) == pi/3 and asin(-sqrt(2)/2) == -pi/4 and abs(2) > 1))
# Example B
out.append(("B", acos(-R(1, 2)) == 2*pi/3 and acos(0) == pi/2 and acos(-sqrt(3)/2) == 5*pi/6))
# Example C
out.append(("C exact", atan(-sqrt(3)) == -pi/3 and atan(1) == pi/4))
out.append(("C calculator", round(math.asin(0.3), 4) == 0.3047 and round(math.acos(-0.85), 4) == 2.5868 and round(math.atan(12), 4) == 1.4877))
out.append(("C reasonable/check", math.pi/2 < math.acos(-0.85) < math.pi and round(math.sin(0.3047), 4) == 0.3000 and round(math.tan(1.4877), 1) == 12.0))
# Example D: ranges by sampling
xs = [-3 + 6*i/6000 for i in range(6001)]
ys = [2*math.asin(x/3) for x in xs]
out.append(("D 2asin(x/3): domain [-3,3], range [-pi,pi]", abs(min(ys) + math.pi) < 1e-9 and abs(max(ys) - math.pi) < 1e-9))
yt = [math.atan(x) + math.pi/2 for x in [-1e6, -10, 0, 10, 1e6]]
out.append(("D atan + pi/2 in (0, pi)", all(0 < y < math.pi for y in yt) and abs(yt[0]) < 1e-5 and abs(yt[-1] - math.pi) < 1e-5))
# mistakes
out.append(("mistakes", asin(-R(1, 2)) == -pi/6 and round(math.asin(0.5), 4) == 0.5236 and abs(math.degrees(math.asin(0.5)) - 30) < 1e-9))
# Practice
out.append(("(a)", [asin(sqrt(2)/2), asin(-1), acos(sqrt(2)/2), acos(-1), atan(-1), atan(sqrt(3)/3)] == [pi/4, -pi/2, pi/4, pi, -pi/4, pi/6]))
out.append(("(b)", [acos(-sqrt(2)/2), asin(-sqrt(3)/2), atan(0), acos(R(1, 2))] == [3*pi/4, -pi/3, 0, pi/3]))
out.append(("(c)", -1.3 < -1 and -1 <= -math.pi/4 <= 1 and round(math.acos(-math.pi/4), 4) == 2.4741 and round(math.atan(50), 4) == 1.5508))
out.append(("(d)", round(math.asin(0.62), 4) == 0.6687 and round(math.acos(-0.4), 4) == 1.9823 and round(math.atan(-7.5), 4) == -1.4382))
out.append(("(e)", sp.cos(5*pi/3) == R(1, 2) and not (0 <= 5*math.pi/3 <= math.pi) and acos(R(1, 2)) == pi/3))
# (f) ranges
y3 = [3*math.acos(-1 + 2*i/2000) for i in range(2001)]
y2 = [math.asin(2*x) for x in [-0.5 + i/2000 for i in range(2001)]]
out.append(("(f)", abs(min(y3)) < 1e-9 and abs(max(y3) - 3*math.pi) < 1e-9 and abs(min(y2) + math.pi/2) < 1e-9 and abs(max(y2) - math.pi/2) < 1e-9 and -math.pi < math.atan(-1e6) - math.pi/2 < math.atan(1e6) - math.pi/2 < 0))
g = lambda a: 2*math.pi - math.acos(a)  # inverse of cos on [pi, 2pi]
out.append(("(g) cos on [pi,2pi] through (pi,-1),(3pi/2,0),(2pi,1); inverse increasing, range [pi,2pi]", sp.cos(pi) == -1 and sp.cos(3*pi/2) == 0 and sp.cos(2*pi) == 1
            and all(abs(math.cos(g(a)) - a) < 1e-12 and math.pi - 1e-12 <= g(a) <= 2*math.pi + 1e-12 for a in [-1, -0.5, 0, 0.5, 1])
            and all(g(a) < g(a + 0.01) for a in [-0.99, -0.5, 0, 0.5, 0.98]) and abs(g(-1) - math.pi) < 1e-12 and abs(g(0) - 3*math.pi/2) < 1e-12 and abs(g(1) - 2*math.pi) < 1e-12))
th = math.atan(1.2/14); code = math.atan(1/12)
out.append(("(h)", round(th, 4) == 0.0855 and round(math.degrees(th), 2) == 4.90 and round(code, 4) == 0.0831 and round(math.degrees(code), 2) == 4.76 and 1.2/14 > 1/12 and round(1.2/14, 4) == 0.0857))
for n, ok in out:
    print(ok, n)
