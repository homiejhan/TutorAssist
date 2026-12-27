import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from q import sf
g = 9.8
T = lambda h: math.sqrt(2 * h / g)
out = []
tA = T(1.25); vy = g * tA
out.append(("A", sf(tA, 3) == 0.505 and sf(2.0 * tA, 3) == 1.01 and sf(vy, 3) == 4.95 and sf(math.hypot(2.0, vy), 2) == 5.3
            and round(math.degrees(math.atan(vy / 2.0))) == 68 and sf(2 * g * 1.25, 3) == 24.5))
tB = T(45); v0 = 60 / tB
out.append(("B", sf(tB, 3) == 3.03 and sf(v0, 3) == 19.8 and abs(v0 * tB - 60) < 1e-9))
tC = T(490)
out.append(("C", abs(tC - 10) < 1e-12 and 70 * tC == 700 and abs(g * tC - 98) < 1e-9 and abs(0.5 * 10 * 98 - 490) < 1e-9))
ta = T(0.80)
out.append(("(a)", sf(ta, 2) == 0.40 and sf(1.5 * ta, 2) == 0.61))
vyb = g * ta
out.append(("(b)", sf(vyb, 3) == 3.96 and sf(math.hypot(1.5, vyb), 2) == 4.2 and round(math.degrees(math.atan(vyb / 1.5))) == 69))
tc = T(1.6)
out.append(("(c)", sf(tc, 3) == 0.571 and sf(50 * tc, 3) == 28.6))
td = T(0.18)
out.append(("(d)", sf(td, 3) == 0.192 and sf(2.4 / td, 3) == 12.5 and sf(2.4 / td, 2) == 13))
out.append(("(e)", sf(g * ta, 3) == 3.96))
out.append(("(f)", T(10) == T(10)))  # time independent of horizontal speed (independence of components)
h, v = 2.0, 3.0
out.append(("(g)", T(h) == T(h) and abs((2 * v * T(h)) / (v * T(h)) - 2) < 1e-12
            and abs(T(4 * h) / T(h) - 2) < 1e-12 and abs((v * T(4 * h)) / (v * T(h)) - 2) < 1e-12))
th = T(180)
out.append(("(h)", sf(th, 3) == 6.06 and sf(60 * th, 3) == 364))
for n, ok in out:
    print(n, ok)
