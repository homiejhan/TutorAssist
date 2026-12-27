"""A1.2.3 Applications of Linear Equations — re-solve each problem from its statement."""
from sympy import symbols, Eq, solve, Rational as R

n, w, x, t, d = symbols('n w x t d')
def sol(eq, v):
    s = solve(eq, v); return s[0] if len(s) == 1 else s

# Example A: three consecutive odd integers sum to 87
nA = sol(Eq(n + (n+2) + (n+4), 87), n)
print(nA == 27 and [nA, nA+2, nA+4] == [27, 29, 31] and all(k % 2 == 1 for k in (27, 29, 31)))
# Example B: l = 2w - 3, P = 42
wB = sol(Eq(2*(2*w - 3) + 2*w, 42), w)
print(wB == 8 and 2*wB - 3 == 13 and 2*13 + 2*8 == 42)
# Example C: Priya x, Jamal x+5; in 4 years sum 35
xC = sol(Eq((x + 4) + (x + 9), 35), x)
print(xC == 11 and xC + 5 == 16 and 15 + 20 == 35)
# Example D: 55t + 65t = 300
tD = sol(Eq(55*t + 65*t, 300), t)
print(tD == R(5, 2) and 55*tD == R('137.5') and 65*tD == R('162.5') and 55*tD + 65*tD == 300)

# Practice
na = sol(Eq(n + (n+1) + (n+2), 96), n);       print(na == 31 and 31 + 32 + 33 == 96)
nb = sol(Eq(n + (n+2) + (n+4), 138), n);      print(nb == 44 and 44 + 46 + 48 == 138 and all(k % 2 == 0 for k in (44, 46, 48)))
wc = sol(Eq(2*(w + 7) + 2*w, 54), w);         print(wc == 10 and wc + 7 == 17 and 2*17 + 2*10 == 54)
xd = sol(Eq(x + 2*x + (x + 20), 180), x);     print(xd == 40 and [xd, 2*xd, xd + 20] == [40, 80, 60] and 40 + 80 + 60 == 180)
xe = sol(Eq(3*x + 12, 2*(x + 12)), x);        print(xe == 12 and 3*xe == 36 and 36 + 12 == 2*(12 + 12))
df = sol(Eq(d/12 + d/8, R('2.5')), d);        print(df == 12 and R(12, 12) + R(12, 8) == R('2.5'))
nh = sol(Eq(n + (n+1) + (n+2), 100), n);      print(nh == R(97, 3) and not nh.is_integer and 100 % 3 != 0)
# common mistakes: 90 min = 1.5 h
print(R(90, 60) == R('1.5'))
