from sympy import *
from fractions import Fraction as Fr
t, x, p, d = symbols('t x p d', positive=True)
out = []
P = 2400 + 150*t - 3*t**2
out.append(("A", diff(P, t).subs(t, 10) == 90 and P.subs(t, 11) == 3687 and P.subs(t, 10) == 3600))
c = Rational(2, 100)*x**2 + 15*x + 400
r = 40*x - Rational(5, 100)*x**2
out.append(("B", diff(c, x).subs(x, 100) == 19 and diff(r, x).subs(x, 100) == 30 and c.subs(x, 101) - c.subs(x, 100) == Rational(1902, 100)
            and Rational(2, 100)*(10201 - 10000) + 15 == Rational(1902, 100)))
T = {0: 70, 4: 180, 8: 260, 12: 310, 16: 335}
out.append(("C", Fr(T[12] - T[8], 4) == Fr(25, 2) and Fr(T[8] - T[4], 4) == 20 and Fr(T[16] - T[12], 4) == Fr(25, 4)))
out.append(("D", Fr(-15, 10)*Fr(1, 10) == Fr(-15, 100)))
# practice
# (a) V in cm^3, t in s, V'(6) = -25: units = output/input; negative -> decreasing at |V'(6)|
Va = {"out": "cm^3", "in": "s", "val": -25}
out.append(("a", Va["out"] + "/" + Va["in"] == "cm^3/s" and Va["val"] < 0 and abs(Va["val"]) == 25))
h = 2 + 6*log(t + 1)
out.append(("b", diff(h, t).subs(t, 4) == Rational(6, 5)))
C = 1500 + 12*x + Rational(4, 1000)*x**2
out.append(("c", diff(C, x).subs(x, 500) == 16 and C.subs(x, 501) - C.subs(x, 500) == Rational(16004, 1000)))
R = 60*x - Rational(1, 10)*x**2
out.append(("d", diff(R, x).subs(x, 200) == 20))
D = {0: 4, 2: 7, 5: 12, 9: 15}
out.append(("e", Fr(D[9] - D[5], 9 - 5) == Fr(3, 4)))
out.append(("f", Fr(-40)*Fr(1, 2) == -20))
# (g) N'(20) = 150: classify each statement; only the rate-at-the-instant reading is correct
opts = {"A": "amount", "B": "total over interval", "C": "constant rate assumed", "D": "rate at instant"}
out.append(("g", [k for k, v in opts.items() if v == "rate at instant"] == ["D"]))
I = 900/d**2
out.append(("h", simplify(diff(I, d) + 1800/d**3) == 0 and diff(I, d).subs(d, 3) == Rational(-200, 3)
            and abs(float(Rational(200, 3)) - 66.7) < 0.05 and abs(diff(I, d).subs(d, 1)) == 1800))
for n, v in out: print(n, v)
