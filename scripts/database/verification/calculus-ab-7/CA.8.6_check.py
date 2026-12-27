from sympy import *
x, y, h = symbols('x y h', real=True)
V = lambda A, v, a, b: integrate(A, (v, a, b))
# Example A
print(V((4 - x**2)**2, x, -2, 2) == Rational(512, 15))
# Example B
print(sorted(solve(Eq(2 - x**2, x**2), x)) == [-1, 1], V((2 - 2*x**2)**2, x, -1, 1) == Rational(64, 15),
      V((2 - x**2)**2 - x**4, x, -1, 1) == Rational(16, 3), float(Rational(64, 15)) < 8)
# Example C
print(V(3*(sqrt(x) - (-sqrt(x))), x, 0, 4) == 32, 3*V(2*sqrt(x), x, 0, 4) == 32)
# Example D
print(V((y**2 - 0)**2, y, 0, 2) == Rational(32, 5))
# Practice
print(V((3 - x)**2, x, 0, 3) == 9)                                        # a
print(V((x - x**2)**2, x, 0, 1) == Rational(1, 30))                       # b
print(V((2*sqrt(9 - x**2))**2, x, -3, 3) == 144)                          # c
print(V((sqrt(x) - x/2)**2, x, 0, 4) == Rational(8, 15))                  # d
print(V(sqrt(x)*2*sqrt(x), x, 0, 9) == 81)                                # e
print(V(5*2*sin(x), x, 0, pi) == 20)                                      # f
print(V((sqrt(y) - (-sqrt(y)))**2, y, 0, 9) == 162)                       # g
print(nsimplify(V((4 - Rational(3, 10)*h)**2, h, 0, 10)) == 70)          # h
