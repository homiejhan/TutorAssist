from sympy import *
import math
n = symbols('n', positive=True, integer=True)
R = Rational
out = []
def ratio(a):
    """lim |a(n+1)/a(n)| computed from the term alone"""
    r = combsimp(simplify(a.subs(n, n + 1)/a))
    return limit(Abs(r) if r.has(-1) else r, n, oo), r
# Example A
aA = n**2/3**n
LA, rA = ratio(aA)
out.append(("A ratio form", simplify(rA - R(1, 3)*((n + 1)/n)**2) == 0))
out.append(("A L=1/3", LA == R(1, 3)))
s10 = sum(R(k*k, 3**k) for k in range(1, 11)); s20 = sum(R(k*k, 3**k) for k in range(1, 21))
print("  A s10, s20:", float(s10), float(s20))
out.append(("A s10~1.4989, s20~1.4999999", abs(float(s10) - 1.4989) < 5e-5 and abs(float(s20) - 1.4999999) < 5e-8))
k = symbols('k', integer=True, positive=True)
out.append(("A sum 3/2", summation(k**2/3**k, (k, 1, oo)) == R(3, 2)))
# Example B
aB = factorial(n)/5**n
LB, rB = ratio(aB)
out.append(("B ratio (n+1)/5", simplify(rB - (n + 1)/5) == 0))
out.append(("B L=oo", LB == oo))
vals = {m: math.factorial(m)/5**m for m in (4, 5, 10, 15)}
print("  B values:", vals)
out.append(("B a4=a5=0.0384, a10~.37, a15~42.8", abs(vals[4] - 0.0384) < 1e-6 and abs(vals[5] - 0.0384) < 1e-6 and abs(vals[10] - 0.37) < 0.005 and abs(vals[15] - 42.8) < 0.05))
out.append(("B ratio>=1 from n=4", all((m + 1)/5 >= 1 for m in range(4, 100))))
# Example C
aC = 4**n/factorial(2*n)
LC, rC = ratio(aC)
out.append(("C ratio", simplify(rC - 4/((2*n + 2)*(2*n + 1))) == 0))
out.append(("C L=0", LC == 0))
out.append(("C 4!/2! = 12", math.factorial(4)//math.factorial(2) == 12 == 4*3))
sC = sum((-1)**m*4**m/math.factorial(2*m) for m in range(0, 30))
out.append(("C sum cos 2", abs(sC - math.cos(2)) < 1e-12 and abs(math.cos(2) + 0.4161) < 5e-5))
# Example D
aD = (n + 1)/n**3
LD, rD = ratio(aD)
out.append(("D ratio", simplify(rD - (n + 2)*n**3/(n + 1)**4) == 0))
out.append(("D L=1", LD == 1))
out.append(("D split", simplify(aD - (1/n**2 + 1/n**3)) == 0))
out.append(("D n=1000 ratio ~0.998", abs(1002*1000**3/1001**4 - 0.998) < 5e-4))
# Mistakes: p-series always 1
out.append(("M 1/n, 1/n^2 -> 1", ratio(1/n)[0] == 1 and ratio(1/n**2)[0] == 1))
# Practice
out.append(("(a)", ratio(7**n/factorial(n))[0] == 0 and simplify(ratio(7**n/factorial(n))[1] - 7/(n + 1)) == 0))
rb = ratio(n*5**n/4**(n + 1))
out.append(("(b)", rb[0] == R(5, 4) and simplify(rb[1] - R(5, 4)*(n + 1)/n) == 0))
rc = ratio(factorial(n + 2)/(factorial(n)*3**n))
out.append(("(c)", rc[0] == R(1, 3) and simplify(rc[1] - (n + 3)/(3*(n + 1))) == 0))
rd = ratio(3**n/(n*2**n))
out.append(("(d)", rd[0] == R(3, 2) and simplify(rd[1] - R(3, 2)*n/(n + 1)) == 0))
re_ = ratio(factorial(n)**2/factorial(2*n))
out.append(("(e)", re_[0] == R(1, 4) and simplify(re_[1] - (n + 1)/(2*(2*n + 1))) == 0))
rf = ratio(10**n/factorial(n + 1))
out.append(("(f)", rf[0] == 0 and simplify(rf[1] - 10/(n + 2)) == 0))
rg = ratio((2*n + 1)/(n**2 + 1))
out.append(("(g) L=1", rg[0] == 1))
out.append(("(g) LCT 2", limit(n*(2*n + 1)/(n**2 + 1), n, oo) == 2))
rh = ratio(n**n/(3**n*factorial(n)))
print("  (h) ratio:", rh[1], " limit:", rh[0])
out.append(("(h) L=e/3", simplify(rh[0] - E/3) == 0 and abs(math.e/3 - 0.906) < 5e-4))
out.append(("(h) ratio form", abs(float((rh[1] - R(1, 3)*(1 + 1/n)**n).subs(n, 7))) < 1e-12))
for name, ok in out:
    print(name, ok)
