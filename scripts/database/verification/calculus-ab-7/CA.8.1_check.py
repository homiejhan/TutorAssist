from sympy import *
x, t, c = symbols('x t c', real=True)
def av(f, a, b, v=x): return integrate(f, (v, a, b)) / (b - a)
# Example A
fA = 6*x - x**2
print(simplify(av(fA, 0, 3) - 6) == 0)
sols = [s for s in solve(Eq(fA, 6), x) if 0 <= s <= 3]
print(len(sols) == 1 and simplify(sols[0] - (3 - sqrt(3))) == 0)
# Example B: semicircle + pieces, compute by integration
gB = integrate(sqrt(4 - x**2), (x, -2, 2)) + integrate(2 - x, (x, 2, 4)) + integrate(-2, (x, 4, 6))
print(simplify(gB/8 - (pi - 3)/4) == 0)
# Example C trapezoid
ts = [0, 3, 5, 9, 12]; Ts = [58, 64, 70, 68, 60]
trap = sum(Rational(ts[i+1]-ts[i], 2)*(Ts[i]+Ts[i+1]) for i in range(4))
print(trap == 785, round(float(trap/12), 1) == 65.4)
# Example D
print(Rational(23 - 5, 7 - 1) == 3)
# mistake bullet: endpoint average for 6x - x^2 on [0,3]
print(Rational(fA.subs(x, 0) + fA.subs(x, 3), 2) == Rational(9, 2))
# Practice
print(av(3*x**2 + 4*x, 1, 3) == 21)                       # a
print(simplify(av(cos(x), 0, pi/2) - 2/pi) == 0)          # b
avc = av(sqrt(x), 0, 9); cs = solve(Eq(sqrt(c), avc), c)
print(avc == 2 and cs == [4])                              # c
f_d = Piecewise((4, x <= 3), (10 - 2*x, x <= 6), (-2, True))
print(integrate(f_d, (x, 0, 8)) / 8 == Rational(11, 8), integrate(f_d, (x, 3, 8)) / 5 == Rational(-1, 5))  # d
tt = [0, 4, 6, 10]; R = [12, 15, 20, 14]
tr = sum(Rational(tt[i+1]-tt[i], 2)*(R[i]+R[i+1]) for i in range(3))
print(tr == 157, float(tr/10) == 15.7)                     # e
Tf = 60 + 12*sin(pi*t/12)
aT = av(Tf, 0, 12, t)
print(simplify(aT - (60 + 24/pi)) == 0, round(float(aT), 1) == 67.6)   # f
print(Rational(4*6 - 9, 3) == 5)                           # g
print(Rational(-1 - 7, 10 - 2) == -1)                      # h
