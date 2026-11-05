from sympy import *
t = symbols('t', real=True)
P = Function('P')
def logistic_sol(k, L, P0):
    return L/(1 + ((L - P0)/P0)*exp(-k*t))
def solves(expr, rhs, P0):
    return simplify(diff(expr, t) - rhs(expr)) == 0 and simplify(expr.subs(t, 0) - P0) == 0
p = symbols('p', positive=True)
# Key idea: vertex of kP - k/L P^2 at L/2, max kL/4; second derivative formula
k, L = symbols('k L', positive=True)
f = k*p*(1 - p/L)
print(solve(diff(f, p), p) == [L/2], simplify(f.subs(p, L/2) - k*L/4) == 0)
print(simplify(diff(f, p)*f - k*(1 - 2*p/L)*f) == 0)   # d2P/dt2 = f'(P) * dP/dt
# Stewart formula solves the DE
P0 = symbols('P0', positive=True)
sol = L/(1 + (L - P0)/P0*exp(-k*t))
print(simplify(diff(sol, t) - k*sol*(1 - sol/L)) == 0, simplify(sol.subs(t, 0) - P0) == 0)
# Demana form equivalence: kD P (M - P) = (kD M) P (1 - P/M)
kD, M = symbols('kD M', positive=True)
print(simplify(kD*p*(M - p) - (kD*M)*p*(1 - p/M)) == 0)
# graph: inflection time for 200/(1+9e^{-0.2t}), second curve P(0)=250 has A = -0.2
print(abs(float(5*log(9)) - 10.986) < 1e-3, Rational(200 - 250, 250) == Rational(-1, 5))
# Example A
fA = Rational(3,10)*p*(1 - p/1200)
print(solve(fA, p) == [1200], fA.subs(p, 600) == 90, Rational(3,10)*(1 - Rational(400,1200)) > 0)
# Example B
sB = logistic_sol(Rational(1,2), 80, 10)
print(solves(sB, lambda q: Rational(1,2)*q*(1 - q/80), 10), simplify(sB - 80/(1 + 7*exp(-t/2))) == 0)
tB = solve(Eq(sB, 60), t)
print(len(tB) == 1 and abs(float(tB[0] - 2*log(21))) < 1e-12 and abs(float(tB[0]) - 6.089) < 1e-3)
print(simplify(80/(p*(80 - p)) - (1/p + 1/(80 - p))) == 0)
# Example C
print(factor(Rational(6,10)*p - Rational(4,10000)*p**2) == factor(Rational(6,10)*p*(1 - p/1500)))
sC = logistic_sol(Rational(6,10), 1500, 2000)
print(simplify(sC - 1500/(1 - Rational(1,4)*exp(-Rational(6,10)*t))) == 0, solves(sC, lambda q: Rational(6,10)*q - Rational(4,10000)*q**2, 2000), limit(sC, t, oo) == 1500)
# Common mistakes: 0.002P(500-P) = 1*P(1-P/500)
print(simplify(Rational(2,1000)*p*(500 - p) - 1*p*(1 - p/500)) == 0)
# Practice
fa = Rational(1,4)*p*(1 - p/600); print(fa.subs(p, 300) == Rational(75, 2))                             # a
fb = Rational(1,100)*p*(250 - p); print(simplify(fb - Rational(5,2)*p*(1 - p/250)) == 0, fb.subs(p,125) == Rational(15625,100))  # b
fc = Rational(12,10)*p - Rational(3,1000)*p**2; print(solve(fc, p) == [400], fc.subs(p, 200) == 120)     # c
sd = logistic_sol(Rational(1,4), 600, 100)
print(simplify(sd - 600/(1 + 5*exp(-t/4))) == 0, abs(float(sd.subs(t, 10)) - 425.40) < 0.01)            # d
te = solve(Eq(sd, 450), t); print(abs(float(te[0] - 4*log(15))) < 1e-12, abs(float(te[0]) - 10.832) < 1e-3)  # e
sf = 10/(1 + 4*exp(-2*t)); print(solves(sf, lambda q: 2*q*(1 - q/10), 2))                                # f
fg = Rational(5,100)*p*(1 - p/1000)
gpp = factor(diff(fg, p)*fg)
print(simplify(gpp - Rational(25,10000)*p*(1 - p/500)*(1 - p/1000)) == 0,
      solve(diff(fg, p), p) == [500], gpp.subs(p, 300) > 0, gpp.subs(p, 700) < 0)                        # g
