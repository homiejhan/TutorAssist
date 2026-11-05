"""A2.5.1 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import Rational, Integer, Symbol, sqrt, root, simplify, Abs, S, nsimplify, symbols, powsimp, cbrt

def real_root(x, n):
    """principal real nth root (odd n allows negative x)."""
    x = S(x)
    if n % 2 == 1 and x < 0:
        return -root(-x, n)
    if n % 2 == 0 and x < 0:
        return None
    return root(x, n)

def ratpow(x, a, b):
    r = real_root(x, b)
    return None if r is None else r**a

res = []
# Example A
res.append(("A 32^(3/5)=8", ratpow(32, 3, 5) == 8))
res.append(("A 81^(-3/4)=1/27", ratpow(81, -3, 4) == Rational(1, 27)))
res.append(("A (-125)^(2/3)=25", ratpow(-125, 2, 3) == 25))
res.append(("A (-16)^(1/4) not real", ratpow(-16, 1, 4) is None))
res.append(("A check 8^(5/3)=32", ratpow(8, 5, 3) == 32))
res.append(("A check 27^(4/3)=81", ratpow(27, 4, 3) == 81))
# Example B (numeric spot checks at negative values)
x, m, y = symbols('x m y', real=True)
res.append(("B 4th root 16x^4 = 2|x| at x=-3", root(16*(-3)**4, 4) == 2*abs(-3)))
res.append(("B 5th root -32 m^10 = -2m^2 at m=-1", real_root(-32*(-1)**10, 5) == -2*(-1)**2))
res.append(("B 5th root -32 m^10 = -2m^2 at m=2", real_root(-32*(2)**10, 5) == -2*(2)**2))
res.append(("B 6th root 64 y^12 = 2y^2 at y=-2", root(64*(-2)**12, 6) == 2*(-2)**2))
# Example C
X, a, b = symbols('X a b', positive=True)
res.append(("C (27x^6)^(2/3)=9x^4", simplify((27*X**6)**Rational(2, 3) - 9*X**4) == 0))
res.append(("C (16a^8/b^4)^(-3/4)=b^3/(8a^6)", simplify((16*a**8/b**4)**Rational(-3, 4) - b**3/(8*a**6)) == 0))
res.append(("C check 16^(-3/4)=1/8", ratpow(16, -3, 4) == Rational(1, 8)))
# Example D
res.append(("D x^(1/3) x^(1/4) = x^(7/12)", simplify(X**Rational(1, 3)*X**Rational(1, 4) - X**Rational(7, 12)) == 0))
res.append(("D numeric 4096: 16*8 = 128 = 2^7", root(4096, 3)*root(4096, 4) == 128 and (2**12)**Rational(7, 12) == 128))
# Practice
res.append(("4a 64^(5/6)=32", ratpow(64, 5, 6) == 32))
res.append(("4b (-243)^(3/5)=-27", ratpow(-243, 3, 5) == -27))
res.append(("4c (49/4)^(-3/2)=8/343", ratpow(Rational(49, 4), -3, 2) == Rational(8, 343)))
# 4d: 4th root of 81 x^8 y^4 = 3 x^2 |y| at several signed values
ok = True
for xv in (-2, 3):
    for yv in (-5, 2):
        ok &= root(81*xv**8*yv**4, 4) == 3*xv**2*abs(yv)
res.append(("4d 4th root 81x^8y^4 = 3x^2|y|", ok))
ok = True
for av in (-2, 3):
    for bv in (-1, 2):
        ok &= real_root(-125*av**9*bv**3, 3) == -5*av**3*bv
res.append(("4e cbrt(-125 a^9 b^3) = -5a^3 b", ok))
n = Symbol('n', positive=True)
res.append(("4f (32 m^10 n^-5)^(3/5) = 8 m^6/n^3", simplify((32*X**10*n**-5)**Rational(3, 5) - 8*X**6/n**3) == 0))
res.append(("4g x^(3/4) x^(1/2) / x^(-1/4) = x^(3/2)", simplify(X**Rational(3, 4)*X**Rational(1, 2)/X**Rational(-1, 4) - X**Rational(3, 2)) == 0))
res.append(("4g numeric x=4 gives 8", (4**Rational(3, 4)*2/4**Rational(-1, 4)) == 8 and 4**Rational(3, 2) == 8))
res.append(("4h S = 6*64^(2/3) = 96", 6*ratpow(64, 2, 3) == 96 and 6*4**2 == 96))
# conceptual: even root |x| rule checked against Stewart-PC §1.2 Property 5; odd/even definitions against Stewart-PC §1.2 "Definition of nth Root"
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
