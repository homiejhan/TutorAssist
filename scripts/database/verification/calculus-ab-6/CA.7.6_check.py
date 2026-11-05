"""Checks for CA.7.6 — every model rebuilt from the problem statement (sympy dsolve for the
DE, then the data), compared with the lesson's numbers."""
import math
import sympy as sp

t = sp.symbols('t', real=True)
k = sp.symbols('k', real=True)
Y = sp.Function('Y')
out = []

def chk(label, cond):
    out.append((label, bool(cond)))

def close(a, b, tol=0.006):
    return abs(float(a) - float(b)) <= tol

# Law of Exponential Change derivation: dy/dt = ky, y(0)=y0 -> y0 e^{kt}
y0 = sp.Symbol('y0', positive=True)
sol = sp.dsolve(sp.Eq(Y(t).diff(t), k * Y(t)), ics={Y(0): y0}).rhs
chk("law y = y0 e^{kt}", sp.simplify(sol - y0 * sp.exp(k * t)) == 0)
# Newton: dT/dt = -k(T - Ts) -> T = Ts + (T0 - Ts) e^{-kt}
Ts, T0 = sp.symbols('T_s T_0', real=True)
solN = sp.dsolve(sp.Eq(Y(t).diff(t), -k * (Y(t) - Ts)), ics={Y(0): T0}).rhs
chk("Newton solved form", sp.simplify(solN - (Ts + (T0 - Ts) * sp.exp(-k * t))) == 0)
kk = sp.Symbol('kk', positive=True)
chk("half-life ln2/k", sp.solve(sp.Eq(sp.exp(-kk * t), sp.Rational(1, 2)), t) == [sp.log(2) / kk])

# Example A
kA = sp.solve(sp.Eq(400 * sp.exp(6 * k), 1000), k)[0]
chk("A k = ln2.5/6 ~ 0.1527", sp.simplify(kA - sp.log(sp.Rational(5, 2)) / 6) == 0 and close(kA, 0.1527, 1e-4))
chk("A doubling 4.54", close(sp.log(2) / kA, 4.54))
tA = sp.solve(sp.Eq(400 * sp.exp(kA * t), 5000), t)[0]
chk("A t=16.54", close(tA, 16.54))
chk("A between 3 and 4 doubling times", 3 * float(sp.log(2) / kA) < float(tA) < 4 * float(sp.log(2) / kA))

# Example B
kB = math.log(2) / 12
chk("B k 0.05776", close(kB, 0.05776, 1e-5))
chk("B y(30)=8.84", close(50 * math.exp(-30 * kB), 8.84))
chk("B t=39.86", close(math.log(10) / kB, 39.86))
chk("B base-1/2 check", close(50 * 0.5**2.5, 8.84) and close(50 * 0.5**(39.86 / 12), 5.00))

# Example C
kC = sp.solve(sp.Eq(22 + 68 * sp.exp(-4 * k), 70), k)[0]
chk("C k = ln(17/12)/4 ~ 0.08708", sp.simplify(kC - sp.log(sp.Rational(17, 12)) / 4) == 0 and close(kC, 0.08708, 1e-5))
tC = sp.solve(sp.Eq(22 + 68 * sp.exp(-kC * t), 40), t)[0]
chk("C t = 4 ln(34/9)/ln(17/12) ~ 15.26", sp.simplify(tC - 4 * sp.log(sp.Rational(34, 9)) / sp.log(sp.Rational(17, 12))) == 0 and close(tC, 15.26))
chk("C check 0.2647", close(math.exp(-0.08708 * 15.26), 0.2647, 1e-4))
chk("C graph slope constant 0.0871", close(kC, 0.0871, 1e-4))

# Example D
chk("D A(10)=3920.78", close(2500 * math.exp(0.45), 3920.78))
chk("D doubling 15.40", close(math.log(2) / 0.045, 15.40))
chk("D annual-compounding contrast differs", abs(2500 * 1.045**10 - 2500 * math.exp(0.45)) > 1)

# Practice
chk("(a) y(5)=17.85", close(80 * math.exp(-1.5), 17.85))
kb = sp.solve(sp.Eq(20 * sp.exp(4 * k), 60), k)[0]
chk("(b) k=ln3/4 ~0.2747", sp.simplify(kb - sp.log(3) / 4) == 0 and close(kb, 0.2747, 1e-4))
chk("(b) y(10)=311.77", close(20 * sp.exp(10 * kb), 311.77))
chk("(c) half-life 30.01", close(math.log(2) / 0.0231, 30.01))
chk("(d) k=0.01733", close(math.log(2) / 40, 0.01733, 1e-5))
chk("(d) 6788.23", close(300 * 2**4.5, 6788.23))
chk("(e) 2933", round(5700 * math.log(0.7) / math.log(0.5)) == 2933)
chk("(f) 5.78%", close(100 * math.log(2) / 12, 5.78))
kg = sp.solve(sp.Eq(30 + (4 - 30) * sp.exp(-15 * k), 10), k)[0]
Tg = 30 - 26 * sp.exp(-45 * kg)
chk("(g) exact 30 - 26000/2197", sp.simplify(Tg - (30 - sp.Rational(26000, 2197))) == 0)
chk("(g) 18.17", close(Tg, 18.17))
kh = sp.solve(sp.Eq(200 * sp.exp(-3 * k), 150), k)[0]
chk("(h) k ~0.09589", sp.simplify(kh - sp.log(sp.Rational(4, 3)) / 3) == 0 and close(kh, 0.09589, 1e-5))
th = sp.solve(sp.Eq(200 * sp.exp(-kh * t), 50), t)[0]
chk("(h) t ~14.46", close(th, 14.46))

for label, ok in out:
    print(ok, label)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
