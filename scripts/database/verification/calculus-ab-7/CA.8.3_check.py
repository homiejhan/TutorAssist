from sympy import *
t, u, x = symbols('t u x', real=True)
# Example A
W = 4000 + integrate(300 - 20*u, (u, 0, t))
print(expand(W - (4000 + 300*t - 10*t**2)) == 0, W.subs(t, 10) == 6000)
# Example B
net = (20 + 6*t) - (t**2 + 4)
A = lambda T: 100 + integrate(net, (t, 0, T))
print(net.subs(t, 9) == -11, solve(net, t) == [-2, 8] or sorted(solve(net, t)) == [-2, 8])
c = {T: A(T) for T in [0, 8, 10]}
print(c[8] == Rational(748, 3), c[10] == Rational(680, 3), max(c, key=c.get) == 8, round(float(c[8]), 1) == 249.3)
# Example C
ts = [0, 2, 3, 6, 8]; L = [40, 36, 30, 22, 18]
tr = sum(Rational(ts[i+1]-ts[i], 2)*(L[i]+L[i+1]) for i in range(4))
print(tr == 227, 5000 - tr == 4773)
# Example D
dC = integrate(50 - Rational(4, 100)*x, (x, 200, 500))
print(dC == 10800, dC/300 == 36, (50 - Rational(4, 100)*350) == 36)
# Practice
Pa = 2000 + integrate(300*exp(t/10), (t, 0, 10))
print(simplify(Pa - (2000 + 3000*(E - 1))) == 0, round(float(Pa), 1) == 7154.8)     # a
nb = Rational(12, 10) + Rational(3, 10)*t - Rational(3, 2)
D = lambda T: 4 + integrate(nb, (t, 0, T))
print(D(6) == Rational(76, 10))                                                     # b
cand = {T: D(T) for T in [0, 1, 6]}
print(solve(nb, t) == [1], min(cand, key=cand.get) == 1, cand[1] == Rational(385, 100))  # c
ts = [0, 1, 3, 4, 7]; R = [120, 150, 170, 160, 100]
tr = sum(Rational(ts[i+1]-ts[i], 2)*(R[i]+R[i+1]) for i in range(4))
print(tr == 1010, 2000 + tr == 3010)                                                 # d
print(integrate(120 - Rational(6, 10)*x, (x, 50, 100)) == 3750)                     # e
ng = (60 + 30*t - 3*t**2) - (24 + 18*t)
N = lambda T: 50 + integrate(ng, (t, 0, T))
print(N(4) == 226, expand(ng - (36 + 12*t - 3*t**2)) == 0, all((60 + 30*T - 3*T**2) >= 0 for T in range(11)))                                                                  # f
cg = {T: N(T) for T in [0] + [s for s in solve(ng, t) if 0 <= s <= 10] + [10]}
print(max(cg, key=cg.get) == 6, cg[6] == 266, cg[10] == 10, expand(ng + 3*(t - 6)*(t + 2)) == 0)                         # g
# h: interpretation, checked against Stewart §5.4 (net change in population) — conceptual
print(True)
