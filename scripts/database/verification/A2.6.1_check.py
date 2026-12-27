"""A2.6.1 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import symbols, Rational, S, simplify, solve, Eq, nsimplify
x = symbols('x', real=True)
res = []
R = Rational
# Example A table
f = lambda t: S(2)**t; g = lambda t: R(1, 2)**t
res.append(("A table f", [f(t) for t in range(-2, 4)] == [R(1, 4), R(1, 2), 1, 2, 4, 8]))
res.append(("A table g", [g(t) for t in range(-2, 4)] == [4, 2, 1, R(1, 2), R(1, 4), R(1, 8)]))
res.append(("A g(x)=f(-x)", all(g(t) == f(-t) for t in range(-3, 4))))
# Example B
f = lambda t: 3*S(2)**(t - 1) - 4
res.append(("B f(1)=-1, f(2)=2, f(0)=-2.5", f(1) == -1 and f(2) == 2 and f(0) == R(-5, 2)))
res.append(("B distances above asymptote 1.5,3,6", [f(t) + 4 for t in (0, 1, 2)] == [R(3, 2), 3, 6]))
# Example C
f = lambda t: -2*R(1, 3)**t + 5
res.append(("C f(0)=3, f(1)=13/3, f(-1)=-1", f(0) == 3 and f(1) == R(13, 3) and f(-1) == -1))
res.append(("C distances below 6,2,2/3", [5 - f(t) for t in (-1, 0, 1)] == [6, 2, R(2, 3)]))
# Example D
a, b = symbols('a b')
sol = solve([Eq(a*b**0 + 1, 3), Eq(a*b + 1, 7)], [a, b], dict=True)
res.append(("D a=2,b=3", any(s[a] == 2 and s[b] == 3 for s in sol)))
res.append(("D f(-1)≈1.67", abs(float(2*S(3)**-1 + 1) - 1.67) < 0.01))
# Practice
res.append(("4a 4^x", [S(4)**t for t in range(-2, 3)] == [R(1, 16), R(1, 4), 1, 4, 16]))
res.append(("4a (1/4)^x", [R(1, 4)**t for t in range(-2, 3)] == [16, 4, 1, R(1, 4), R(1, 16)]))
f = lambda t: S(2)**(t + 3) - 1
res.append(("4b anchor (-3,0), (-2,1), y-int 7", f(-3) == 0 and f(-2) == 1 and f(0) == 7))
f = lambda t: -3*R(1, 2)**t
res.append(("4c (0,-3),(1,-1.5),(-1,-6)", f(0) == -3 and f(1) == R(-3, 2) and f(-1) == -6))
f = lambda t: 2*R(1, 5)**(t - 2) + 3
res.append(("4d (2,5),(3,3.4), y-int 53, decay base", f(2) == 5 and f(3) == R(17, 5) and f(0) == 53 and R(1, 5) < 1 and R(1, 5)**-2 == 25))
# Example C/D graph points
fC = lambda t: -2*R(1, 3)**t + 5
res.append(("C graph points (-1,-1),(0,3),(1,13/3)", (fC(-1), fC(0), fC(1)) == (-1, 3, R(13, 3))))
fD = lambda t: 2*S(3)**t + 1
res.append(("D graph points (0,3),(1,7)", (fD(0), fD(1)) == (3, 7)))
res.append(("4e (1/3)^-x = 3^x", simplify(R(1, 3)**(-x) - 3**x) == 0))
sol = solve([Eq(a + (-2), -1), Eq(a*b - 2, 1)], [a, b], dict=True)
res.append(("4f a=1,b=3", any(s[a] == 1 and s[b] == 3 for s in sol)))
res.append(("4f 3^-1 - 2 ≈ -1.67", abs(float(S(3)**-1 - 2) + 1.67) < 0.01))
f = lambda t: -4*S(2)**(t - 3) + 6
res.append(("4g y-int 5.5", f(0) == R(11, 2)))
V = 24000*0.85**3
res.append(("4h V(3)=14739", round(V) == 14739 and abs(0.85**3 - 0.614125) < 1e-12))
# Parent features (domain, range, intercept (0,1), asymptote y=0, b>1 increasing) checked against Blakely-ACA §11.1 "Summary of Graphs" and Larson-PWL §3.1 p. 41; definition y = a·b^x with b>0 against Foerster-AT §6-1 p. 229.
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
