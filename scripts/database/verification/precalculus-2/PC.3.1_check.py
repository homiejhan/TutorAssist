from fractions import Fraction as F
import math
import sympy as sp

out = []
def chk(name, cond):
    out.append((name, bool(cond)))

# Example A
xs = [0, 2, 4, 6, 8]
f = [5, 11, 17, 23, 29]; g = [5, 20, 80, 320, 1280]; h = [5, 9, 17, 33, 65]
df = [f[i+1]-f[i] for i in range(4)]
chk("A f linear d=6", df == [6]*4)
chk("A f(x)=3x+5", all(3*x+5 == y for x, y in zip(xs, f)))
rg = [F(g[i+1], g[i]) for i in range(4)]
chk("A g ratio 4", rg == [4]*4)
chk("A g(x)=5*2^x", all(5*2**x == y for x, y in zip(xs, g)))
dh = [h[i+1]-h[i] for i in range(4)]; rh = [h[i+1]/h[i] for i in range(4)]
chk("A h neither", len(set(dh)) > 1 and len(set(round(r, 6) for r in rh)) > 1)
chk("A h ratios printed", [round(r, 2) for r in rh] == [1.8, 1.89, 1.94, 1.97])

# Example B: exponential through (3,200),(5,128)
b, a = sp.symbols('b a', positive=True)
sol = sp.solve([a*b**3-200, a*b**5-128], [a, b], dict=True)[0]
chk("B b=0.8", sp.nsimplify(sol[b]) == sp.Rational(4, 5))
chk("B a=390.625", sp.nsimplify(sol[a]) == sp.Rational(390625, 1000))
fB = lambda x: F(390625, 1000)*F(4, 5)**x
chk("B f(7)=81.92", fB(7) == F(8192, 100))
chk("B f(9)=52.4288", fB(9) == F(524288, 10000))
chk("B f(1)=312.5", fB(1) == F(3125, 10))
L = lambda x: 308-36*x
chk("B L through pts", L(3) == 200 and L(5) == 128)
chk("B L(7)=56 L(9)=-16 L(1)=272", (L(7), L(9), L(1)) == (56, -16, 272))
chk("B graph window holds f(0)=390.6 and L(10)=-52", -60 <= L(10) and fB(0) <= 400)

# Example C
d = F(192-12, 4)
chk("C d=45", d == 45)
chk("C a10 arith=327", 12 + 7*d == 327)
r = sp.symbols('r')
roots = [s for s in sp.solve(r**4-16, r) if s.is_real]
chk("C real roots ±2", set(roots) == {2, -2})
chk("C a10 geo=1536", 192*2**3 == 1536)
chk("C a_n=3*2^(n-1)", all(3*2**(n-1) == v for n, v in [(3, 12), (7, 192), (10, 1536)]))

# Example D: h(x) = 5 + 2 log2(x/3)
hD = lambda x: 5 + 2*math.log2(x/3)
chk("D h(3)=5,h(12)=9", math.isclose(hD(3), 5) and math.isclose(hD(12), 9))
chk("D h(48)=13", math.isclose(hD(48), 13))
chk("D h(0.75)=1", math.isclose(hD(0.75), 1))
chk("D h(6)=7", math.isclose(hD(6), 7))

# Practice (a)
xa = [1, 3, 5, 7]; fa = [2, 8, 32, 128]; ga = [7, 4, 1, -2]; ha = [3, 6, 12, 21]
chk("(a) f=2^x", all(2**x == y for x, y in zip(xa, fa)))
chk("(a) g=-1.5x+8.5", all(F(-3, 2)*x + F(17, 2) == y for x, y in zip(xa, ga)))
chk("(a) h neither", len({ha[i+1]-ha[i] for i in range(3)}) > 1 and len({F(ha[i+1], ha[i]) for i in range(3)}) > 1)
# (b)
sol = sp.solve([a*b-81, a*b**3-36], [a, b], dict=True)[0]
chk("(b) b=2/3 a=121.5", sol[b] == sp.Rational(2, 3) and sol[a] == sp.Rational(243, 2))
chk("(b) f(5)=16", sol[a]*sol[b]**5 == 16)
# (c)
m = F(19-7, 4); Lc = lambda x: 7 + m*(x-2)
chk("(c) L(10)=31", Lc(10) == 31)
chk("(c) L(x+4)-L(x)=12", Lc(9)-Lc(5) == 12)
sol = sp.solve([a*b**2-7, a*b**6-19], [a, b], dict=True)[0]
E10 = sol[a]*sol[b]**10
chk("(c) E(10)=361/7", sp.simplify(E10 - sp.Rational(361, 7)) == 0 and round(361/7, 2) == 51.57)
# (d)
d = F(58-23, 5); a1 = 23-3*d
chk("(d) d=7 a1=2 a20=135", d == 7 and a1 == 2 and a1 + 19*d == 135 and 7*20-5 == 135)
# (e)
chk("(e) r=3 a7=4374", 6*3**3 == 162 and 6*3**6 == 4374)
# (f)
kf = lambda x: 1 + 3*math.log(x/2, 5)
chk("(f) k(2)=1 k(10)=4", math.isclose(kf(2), 1) and math.isclose(kf(10), 4))
chk("(f) 7 10 -2", all(math.isclose(kf(x), v) for x, v in [(50, 7), (250, 10), (0.4, -2)]))
# (g)
chk("(g) 1.04^5=1.2167", round(1.04**5, 4) == 1.2167 and round((1.04**5-1)*100, 2) == 21.67)
# (h)
A = lambda t: 48000 + 2000*t; B = lambda t: 45000*1.06**t
chk("(h) A(10)=68000", A(10) == 68000)
chk("(h) B(10)=80588.15", round(B(10), 2) == 80588.15)
chk("(h) t=3 values", round(B(3), 2) == 53595.72 and A(3) == 54000)
chk("(h) t=4 values", round(B(4), 2) == 56811.46 and A(4) == 56000)
first = next(t for t in range(0, 50) if B(t) > A(t))
chk("(h) first year B>A is 4", first == 4)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
