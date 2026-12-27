from sympy import *
from mpmath import quad, sin as ms, asin as masin, pi as mpi, mpf
th = symbols('theta', real=True)
def A(f, a, b): return simplify(integrate(Rational(1, 2)*f, (th, a, b)))
# Example A
print(sorted(solveset(4*cos(th) - 2, th, Interval(-pi, pi))) == [-pi/3, pi/3])
EA = A(16*cos(th)**2 - 4, -pi/3, pi/3)
print(simplify(EA - (4*pi/3 + 2*sqrt(3))) == 0, abs(float(EA) - 7.653) < 5e-4)
lens = 2*4*acos(Rational(1, 2)) - 1*sqrt(12)
print(simplify(lens - (8*pi/3 - 2*sqrt(3))) == 0, simplify(4*pi - lens - EA) == 0)
# Example B
EB = 2*(A(4, 0, pi/3) + A(16*cos(th)**2, pi/3, pi/2))
print(simplify(EB - (8*pi/3 - 2*sqrt(3))) == 0, abs(float(EB) - 4.913) < 5e-4, simplify(EA + EB - 4*pi) == 0,
      simplify(A(16*cos(th)**2, pi/3, pi/2) - (2*pi/3 - sqrt(3))) == 0)
# Example C
print(sorted(solveset(2 + 2*sin(th) - 3, th, Interval(0, 2*pi))) == [pi/6, 5*pi/6],
      simplify(expand((2 + 2*sin(th))**2 - 9) - (-3 + 8*sin(th) - 2*cos(2*th))) == 0)
EC = A((2 + 2*sin(th))**2 - 9, pi/6, 5*pi/6)
print(simplify(EC - (9*sqrt(3) - 2*pi)/2) == 0, abs(float(EC) - 4.653) < 5e-4)
# Practice
r1, r2 = 1 + cos(th), 1 - cos(th)
print(sorted(solveset(r1 - r2, th, Interval.Ropen(0, 2*pi))) == [pi/2, 3*pi/2], r1.subs(th, pi/2) == 1,
      r1.subs(th, pi) == 0, r2.subs(th, 0) == 0)                                                                    # a
Pb = 4*A(r2**2, 0, pi/2)
print(simplify(Pb - (3*pi/2 - 4)) == 0, all(float((r2 - r1).subs(th, s)) <= 0 for s in [0.1, 0.8, 1.5]))           # b
Pc = A((2 + cos(th))**2 - 4, -pi/2, pi/2)
print(simplify(Pc - (4 + pi/4)) == 0)                                                                              # c
outer = A((1 + 2*cos(th))**2, -2*pi/3, 2*pi/3); inner = A((1 + 2*cos(th))**2, 2*pi/3, 4*pi/3)
print(simplify(outer - (2*pi + 3*sqrt(3)/2)) == 0, simplify(inner - (pi - 3*sqrt(3)/2)) == 0, simplify(outer - inner - (pi + 3*sqrt(3))) == 0)  # d
t1 = float(masin(mpf(1)/3)) if False else float(asin(Rational(1, 3))); t2 = float(pi) - t1
Pe = 0.5*quad(lambda t: 16*ms(t)**2 - (1 + ms(t))**2, [t1, t2])
print(abs(t1 - 0.3398) < 1e-4, abs(t2 - 2.8018) < 1e-4, abs(float(Pe) - 8.473) < 5e-4)                            # e
wrong = A(cos(th)**2, -pi/2, pi/2)
print(wrong == pi/4, abs(float(wrong) - 0.785) < 5e-4)                                                              # f
Pg = A(4, 0, pi) + A((2 + 2*sin(th))**2, pi, 2*pi)
print(simplify(A((2 + 2*sin(th))**2, pi, 2*pi) - (3*pi - 8)) == 0, simplify(Pg - (5*pi - 8)) == 0, abs(float(Pg) - 7.708) < 5e-4)  # g
