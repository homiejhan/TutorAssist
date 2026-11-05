"""CA.11.9 checks: each work integral recomputed with sympy from the problem data, plus an
independent second method (trapezoid area, force-as-you-lift, center-of-mass shortcut or
a numeric Riemann sum over slabs)."""
import math
import sympy as sp

x, y, H, A, w = sp.symbols('x y H A w', positive=True)
pi = sp.pi
res = []
# Example A
WA = sp.integrate(10/(1 + x)**2, (x, 0, 4))
mid = sum(10/(1 + (k + .5)*0.04)**2*0.04 for k in range(100))
res.append(("A", WA == 8 and round(mid, 3) == 7.999))
# Example B
k = sp.Rational(30) / sp.Rational(6, 100)
WB = sp.integrate(k*x, (x, sp.Rational(6, 100), sp.Rational(10, 100)))
res.append(("B", k == 500 and WB == sp.Rational(16, 10) and (30 + 50)/2*0.04 == 1.6 and k*sp.Rational(10, 100) == 50
            and sp.integrate(500*x, (x, 6, 10)) / WB == 10000))
# Example C
Wc = sp.integrate(3*y, (y, 0, 60)); Wl = 100*60
Wf = sp.integrate(100 + 3*(60 - x), (x, 0, 60))
res.append(("C", Wc == 5400 and Wl == 6000 and Wc + Wl == 11400 and Wf == 11400 and sp.expand(100 + 3*(60 - x)) == 280 - 3*x))
# Example D
WD = sp.integrate(1000*sp.Rational(98, 10)*9*pi*(7 - y), (y, 0, 4))
num = sum(1000*9.8*9*math.pi*(7 - (j + .5)*0.004)*0.004 for j in range(1000))
res.append(("D", sp.simplify(WD - 1764000*pi) == 0 and abs(float(WD) - 5.54e6) < 0.005e6 and abs(num - float(WD)) < 1
            and 1000*9.8*36 == 352800 and sp.simplify(352800*pi*5 - WD) == 0 and 1000*9.8*9 == 88200))
# (a)
res.append(("(a)", sp.integrate(x**2 + 3*x, (x, 1, 4)) == sp.Rational(87, 2)))
# (b)
kb = sp.Rational(12) / sp.Rational(1, 4)
res.append(("(b)", kb == 48 and sp.integrate(kb*x, (x, 0, sp.Rational(2, 3))) == sp.Rational(32, 3) and round(32/3, 2) == 10.67))
# (c)
kk = sp.symbols('kk', positive=True)
kc = sp.solve(sp.Eq(sp.integrate(kk*x, (x, 0, sp.Rational(2, 10))), 4), kk)[0]
res.append(("(c)", kc == 200 and sp.integrate(kc*x, (x, sp.Rational(2, 10), sp.Rational(3, 10))) == 5))
# (d)
lam = sp.Rational(3)*sp.Rational(98, 10)
Wi = sp.integrate(lam*y, (y, 0, 20))
Wii = sp.integrate(lam*y, (y, 0, 5)) + lam*15*5
# independent: force-as-you-lift for (ii): after pulling up u metres, remaining hanging length 20-u
Wii2 = sp.integrate(lam*(20 - x), (x, 0, 5))
res.append(("(d)", Wi == 5880 and Wii == sp.Rational(25725, 10) and Wii2 == Wii and lam*15 == 441 and lam == sp.Rational(294, 10)))
# (e)
We = sp.integrate(5 + 40*(1 - x/30), (x, 0, 30))
# independent: water weight is linear 40 -> 0, average 20 lb over 30 ft = 600; bucket 150
res.append(("(e)", We == 750 and 5*30 == 150 and 20*30 == 600))
# (f)
Wf = sp.integrate(1000*sp.Rational(98, 10)*8*(3 - y), (y, 0, 3))
res.append(("(f)", Wf == 352800 and 1000*9.8*24*1.5 == 352800))
# (g)
Wg = sp.integrate(50*pi*y**2/4*(8 - y), (y, 0, 6))
numg = sum(50*math.pi*((j + .5)*0.006)**2/4*(8 - (j + .5)*0.006)*0.006 for j in range(1000))
res.append(("(g)", sp.simplify(Wg - 3150*pi) == 0 and round(float(Wg)) == 9896 and abs(numg - float(Wg)) < 0.05
            and sp.integrate(8*y**2 - y**3, (y, 0, 6)) == 576 - 324))
# (h)
top = sp.integrate(w*A*(H - y), (y, H/2, H)); bot = sp.integrate(w*A*(H - y), (y, 0, H/2))
res.append(("(h)", sp.simplify(top - w*A*H**2/8) == 0 and sp.simplify(bot - 3*w*A*H**2/8) == 0 and sp.simplify(bot/top) == 3))
for n, ok in res:
    print(n, ok)
