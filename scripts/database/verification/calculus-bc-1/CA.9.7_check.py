from sympy import *
from mpmath import quad, cos as mc, sin as ms, acos as macos, asin as masin, pi as mpi
th = symbols('theta', real=True)
def A(r, a, b): return simplify(integrate(Rational(1, 2)*r**2, (th, a, b)))
# Example A
print(A(3 + 2*cos(th), 0, 2*pi) == 11*pi, abs(float(11*pi) - 34.558) < 5e-4)
print(simplify(expand((3 + 2*cos(th))**2) - (11 + 12*cos(th) + 2*cos(2*th))) == 0)
# Example B
print(sorted(solveset(sin(3*th), th, Interval(0, pi/3))) == [0, pi/3], A(4*sin(3*th), 0, pi/3) == 4*pi/3,
      Rational(1, 2)*16*pi/3 == 2*(4*pi/3), A(4*sin(3*th), 0, pi) == 4*pi)
# Example C
t1 = acos(Rational(-1, 3)); t2 = 2*pi - t1
nC = 0.5*quad(lambda t: (1 + 3*mc(t))**2, [float(t1), float(t2)])
exactC = Rational(11, 2)*acos(Rational(1, 3)) - 3*sqrt(2)
F = Rational(11, 4)*th + 3*sin(th) + Rational(9, 8)*sin(2*th)
print(abs(float(t1) - 1.9106) < 1e-4, abs(float(t2) - 4.3726) < 1e-4, abs(float(nC) - 2.528) < 5e-4,
      simplify(diff(F, th) - Rational(1, 2)*(1 + 3*cos(th))**2) == 0, abs(float(F.subs(th, t2) - F.subs(th, t1)) - float(exactC)) < 1e-12,
      abs(float(exactC) - float(nC)) < 1e-9)
print(all(float((1 + 3*cos(th)).subs(th, s)) < 0 for s in [2.0, 3.0, 4.3]) and float(((1 + 3*cos(th))*cos(th)).subs(th, 3.0)) > 0)
# Practice
print(A(6*sin(th), 0, pi) == 9*pi, A(6*sin(th), 0, 2*pi) == 18*pi)                       # gold box (twice-around)
print(A(8*cos(th), 0, pi) == 16*pi, pi*4**2 == 16*pi, simplify((8*cos(th))**2 - 8*(8*cos(th))*cos(th)) == 0)   # a: r^2 = 8x -> (x-4)^2+y^2=16
print(A(2 + cos(th), 0, 2*pi) == 9*pi/2)                                                 # b
print(A(3*cos(2*th), -pi/4, pi/4) == 9*pi/8)                                             # c
print(A(th, 0, pi) == pi**3/6, abs(float(pi**3/6) - 5.168) < 5e-4)                       # d
print(simplify(A(2 + 2*sin(th), 0, pi/2) - (3*pi + 8)/2) == 0, abs(float((3*pi + 8)/2) - 8.712) < 5e-4)   # e
a1 = float(pi + asin(Rational(3, 4))); a2 = float(2*pi - asin(Rational(3, 4)))
nf = 0.5*quad(lambda t: (3 + 4*ms(t))**2, [a1, a2])
print(abs(a1 - 3.9897) < 1e-4, abs(a2 - 5.4351) < 1e-4, abs(float(nf) - 0.381) < 5e-4)   # f
print(A(10 + 5*cos(th), 0, 2*pi) == Rational(225, 2)*pi, abs(float(Rational(225, 2)*pi) - 353.429) < 5e-4)   # g
