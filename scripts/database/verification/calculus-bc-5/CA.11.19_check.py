from sympy import *
import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import argrelmax
R, W = symbols('R W', real=True)
def equil(fR, fW):
    return set(tuple(s) for s in solve([fR, fW], [R, W], dict=False))
# A: (ii) logistic carrying capacity
x = symbols('x')
print('A', set(solve(Rational(2, 10)*x - Rational(4, 100000)*x**2, x)) == {0, 5000}, Rational(2, 10)/Rational(4, 100000) == 5000)
# B
fR = Rational(1, 10)*R - Rational(2, 1000)*R*W; fW = -Rational(5, 100)*W + Rational(1, 10000)*R*W
print('B', equil(fR, fW) == {(0, 0), (500, 50)}, fR.subs({R: 500, W: 50}) == 0, fW.subs({R: 500, W: 50}) == 0)
# C
print('C rates', fR.subs({R: 500, W: 20}) == 30, fW.subs({R: 500, W: 20}) == 0)
def run(k, a, r, b, R0, W0, T):
    f = lambda t, z: [k*z[0] - a*z[0]*z[1], -r*z[1] + b*z[0]*z[1]]
    s = solve_ivp(f, [0, T], [R0, W0], rtol=1e-10, atol=1e-10, max_step=0.05)
    Rs, Ws = s.y; t = s.t
    iR = argrelmax(Rs)[0][0]; iW = argrelmax(Ws)[0][0]
    return Rs.max(), Rs.min(), Ws.max(), Ws.min(), t[iR] < t[iW], Ws[iR], Rs[iW], k*np.log(W0) - a*W0 + r*np.log(R0) - b*R0
Rmax, Rmin, Wmax, Wmin, first, W_at_Rmax, R_at_Wmax, H0 = run(0.1, 0.002, 0.05, 0.0001, 500, 20, 400)
print('C', round(Rmax) == 1290, round(Rmin) == 126, round(Wmax) == 101, round(Wmin) == 20, first, abs(W_at_Rmax - 50) < 0.5, abs(R_at_Wmax - 500) < 3,
      abs(H0 - 0.5203036) < 1e-7)
# practice system
fR = Rational(6, 100)*R - Rational(3, 1000)*R*W; fW = -Rational(4, 100)*W + Rational(8, 10000)*R*W
print('b', equil(fR, fW) == {(0, 0), (50, 20)})
print('c', fR.subs({R: 50, W: 10}) == Rational(3, 2), fW.subs({R: 50, W: 10}) == 0)
print('d', fR.subs({R: 80, W: 20}) == 0, fW.subs({R: 80, W: 20}) == Rational(48, 100))
gR = Rational(4, 10)*R*(1 - R/1000) - Rational(1, 100)*R*W; gW = -Rational(3, 10)*W + Rational(1, 1000)*R*W
print('e', equil(gR, gW) == {(0, 0), (1000, 0), (300, 28)})
k, a, r, b = symbols('k a r b', positive=True)
Rt, Wt = symbols('Rt Wt', positive=True)
H = k*log(Wt) - a*Wt + r*log(Rt) - b*Rt
dHdt = diff(H, Wt)*(-r*Wt + b*Rt*Wt) + diff(H, Rt)*(k*Rt - a*Rt*Wt)
print('f', simplify(dHdt) == 0)
Rmax, Rmin, Wmax, Wmin, first, W_at_Rmax, R_at_Wmax, H0 = run(0.06, 0.003, 0.04, 0.0008, 50, 10, 600)
print('g', round(Rmax) == 98, round(Rmin) == 21, round(Wmax) == 35, round(Wmin) == 10, first, abs(W_at_Rmax - 20) < 0.3, abs(R_at_Wmax - 50) < 1,
      abs(H0 - 0.2246360) < 1e-7)
