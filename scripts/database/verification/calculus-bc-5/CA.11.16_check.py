import math
from fractions import Fraction as Fr
from scipy.integrate import quad
import sympy as sp
def simpson(f, a, b, n):
    h = (b - a)/n
    s = f(a) + f(b) + sum((4 if i % 2 else 2)*f(a + i*h) for i in range(1, n))
    return h/3*s
def trap(f, a, b, n):
    h = (b - a)/n
    return h/2*(f(a) + f(b) + 2*sum(f(a + i*h) for i in range(1, n)))
def ceil_n(x, even=False):
    n = math.floor(x) + 1
    if even and n % 2: n += 1
    return n
X = sp.symbols('x')
# graph parabola through (0,2),(2,2+sin2),(4,2+sin4)
A, B = -0.32193, 1.09851
print('graph', abs(4*A + 2*B + 2 - (2 + math.sin(2))) < 1e-4, abs(16*A + 4*B + 2 - (2 + math.sin(4))) < 1e-4)
# A
f = lambda x: 1/(1 + x*x)
S = simpson(f, 0, 1, 4); T = trap(f, 0, 1, 4)
print('A', round(S, 6) == 0.785392, round(abs(S - math.pi/4), 6) == 0.000006, round(T, 6) == 0.782794, round(abs(T - math.pi/4), 4) == 0.0026,
      380 < abs(T - math.pi/4)/abs(S - math.pi/4) < 450, Fr(1, 1 + Fr(1, 16)) == Fr(16, 17))
# B
f2 = sp.diff(sp.log(X), X, 2); f4 = sp.diff(sp.log(X), X, 4)
print('B derivs', sp.simplify(f2 + 1/X**2) == 0, sp.simplify(f4 + 6/X**4) == 0)
nT = ceil_n(math.sqrt(8/(12*0.001))); nM = ceil_n(math.sqrt(8/(24*0.001))); nS = ceil_n((192/(180*0.001))**0.25, True)
print('B', nT == 26, nM == 19, nS == 6, round(192/(180*1296), 5) == 0.00082, round(192/(180*256), 4) == 0.0042)
# C
v = [0, 9, 16, 21, 24, 25, 24]
S6 = Fr(2, 3)*(v[0] + 4*v[1] + 2*v[2] + 4*v[3] + 2*v[4] + 4*v[5] + v[6])
T6 = 1*(v[0] + 2*sum(v[1:6]) + v[6])
print('C', S6 == 216, T6 == 214)
# D
g = lambda x: math.exp(x/2)
S = simpson(g, 0, 2, 4); ex = 2*(math.e - 1); bound = (math.e/16)*2**5/(180*4**4)
print('D', round(S, 6) == 3.436638, round(bound, 6) == 0.000118, abs(bound - math.e/23040) < 1e-15, round(abs(ex - S), 6) == 0.000074, abs(ex - S) < bound,
      sp.simplify(sp.diff(sp.exp(X/2), X, 4) - sp.exp(X/2)/16) == 0)
# a
k = lambda x: math.sqrt(1 + x**3)
print('a', round(simpson(k, 0, 2, 4), 6) == 3.239611, round(quad(k, 0, 2)[0], 6) == 3.241309)
# b
S = simpson(math.sin, 0, math.pi, 4)
print('b', round(S, 6) == 2.004560, abs(S - math.pi/12*(4*math.sqrt(2) + 2)) < 1e-12, round(abs(S - 2), 6) == 0.004560, round(math.pi**5/(180*256), 6) == 0.006641)
# c
print('c', ceil_n(math.sqrt(math.e/(12e-4))) == 48, ceil_n(math.sqrt(math.e/(24e-4))) == 34, ceil_n((math.e/(180e-4))**0.25, True) == 4,
      round(math.e/12e-4, 1) == 2265.2, round(math.e/24e-4, 1) == 1132.6, round(math.e/180e-4, 1) == 151.0)
# d
r = [12, 15, 17, 18, 16, 13, 10]
Sd = Fr(5, 3)*(r[0] + 4*r[1] + 2*r[2] + 4*r[3] + 2*r[4] + 4*r[5] + r[6])
print('d', Sd == Fr(5, 3)*272, round(float(Sd), 1) == 453.3)
# e
p = lambda x: x**3 - 2*x + 1
print('e', simpson(p, 0, 2, 2) == 2, abs(simpson(p, 0, 2, 6) - 2) < 1e-12, sp.integrate(X**3 - 2*X + 1, (X, 0, 2)) == 2, sp.diff(X**3 - 2*X + 1, X, 4) == 0)
# f
e = lambda x: math.exp(-x*x)
S = simpson(e, 0, 1, 4)
f4 = sp.diff(sp.exp(-X**2), X, 4)
mx = max(abs(float(f4.subs(X, i/1000))) for i in range(1001))
print('f', round(S, 6) == 0.746855, sp.simplify(f4 - (16*X**4 - 48*X**2 + 12)*sp.exp(-X**2)) == 0, mx <= 12 + 1e-12,
      round(12/(180*256), 6) == 0.000260, round(quad(e, 0, 1)[0], 6) == 0.746824)
# g
print('g', 2**2 == 4 and 2**4 == 16, abs(0.0048/16 - 0.0003) < 1e-15)
