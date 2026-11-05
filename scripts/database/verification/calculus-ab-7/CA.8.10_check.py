from sympy import *
x, y = symbols('x y', real=True)
wash = lambda R, r, v, a, b: pi*integrate(expand(R**2 - r**2), (v, a, b))
# Example A
VA = wash(2*x, x**2, x, 0, 2)
print(simplify(VA - 64*pi/15) == 0, simplify(Rational(1, 3)*pi*16*2 - 32*pi/5 - VA) == 0)
# Example B
VB = wash(sqrt(y), y/2, y, 0, 4)
print(simplify(VB - 8*pi/3) == 0)
# independent check of B by shells (different method): 2*pi*int x*(2x - x^2) dx
print(simplify(2*pi*integrate(x*(2*x - x**2), (x, 0, 2)) - 8*pi/3) == 0)
# Example C
VC = wash(sqrt(x), 1, x, 1, 4)
print(simplify(VC - 9*pi/2) == 0, simplify(pi*integrate(x, (x, 1, 4)) - 3*pi - VC) == 0)
# Practice
print(simplify(wash(x, x**3, x, 0, 1) - 4*pi/21) == 0)                    # a
print(simplify(wash(sqrt(x), x**2, x, 0, 1) - 3*pi/10) == 0)              # b
print(simplify(wash(4, x**2, x, -2, 2) - 256*pi/5) == 0)                  # c
print(simplify(wash(4, y**2, y, 0, 2) - 128*pi/5) == 0,
      simplify(2*pi*integrate(x*sqrt(x), (x, 0, 4)) - 128*pi/5) == 0)     # d (shell cross-check)
print(simplify(wash(sqrt(y), y, y, 0, 1) - pi/6) == 0,
      simplify(2*pi*integrate(x*(x - x**2), (x, 0, 1)) - pi/6) == 0)      # e (shell cross-check)
Vf = wash(E, exp(x), x, 0, 1)
print(simplify(Vf - pi*(exp(2) + 1)/2) == 0, round(float(Vf), 2) == 13.18)  # f
Vg = wash(sec(x), 1, x, 0, pi/4)
print(simplify(Vg - (pi - pi**2/4)) == 0, round(float(Vg), 3) == 0.674)    # g
stud = pi*integrate((x - x**2/2)**2, (x, 0, 2)); corr = wash(x, x**2/2, x, 0, 2)
print(simplify(stud - 4*pi/15) == 0, simplify(corr - 16*pi/15) == 0)        # h
