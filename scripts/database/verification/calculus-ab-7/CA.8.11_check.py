from sympy import *
x, y = symbols('x y', real=True)
wash = lambda R, r, v, a, b: pi*integrate(expand(R**2 - r**2), (v, a, b))
def pappus_h(top, bot, a, b, k):
    # independent check (Pappus): V = 2*pi*A*|ybar - k| for a region between top>=bot, axis y = k
    A = integrate(top - bot, (x, a, b)); ybar = integrate((top**2 - bot**2)/2, (x, a, b))/A
    return 2*pi*A*abs(ybar - k)
def pappus_v(top, bot, a, b, h):
    A = integrate(top - bot, (x, a, b)); xbar = integrate(x*(top - bot), (x, a, b))/A
    return 2*pi*A*abs(xbar - h)
# Example A
VA = wash(2*x + 1, x**2 + 1, x, 0, 2)
print(simplify(VA - 104*pi/15) == 0, simplify(pappus_h(2*x, x**2, 0, 2, -1) - VA) == 0, VA > 64*pi/15)
# Example B
VB = wash(3 - y/2, 3 - sqrt(y), y, 0, 4)
print(simplify(VB - 16*pi/3) == 0, simplify(pappus_v(2*x, x**2, 0, 2, 3) - VB) == 0)
# Example C
VC = wash(6, y**2 + 2, y, 0, 2)
print(simplify(VC - 704*pi/15) == 0, simplify(pappus_v(sqrt(x), 0, 0, 4, -2) - VC) == 0, float(VC) < float(64*pi))
# Practice
Va = wash(x + 2, x**2 + 2, x, 0, 1); print(simplify(Va - 4*pi/5) == 0, simplify(pappus_h(x, x**2, 0, 1, -2) - Va) == 0,
      expand((x + 2)**2 - (x**2 + 2)**2) == 4*x - 3*x**2 - x**4)   # a
Vb = wash(3 - x**2, 3 - (2 - x**2), x, -1, 1); print(simplify(Vb - 32*pi/3) == 0, simplify(pappus_h(2 - x**2, x**2, -1, 1, 3) - Vb) == 0,
      solve(x**2 - (2 - x**2), x) == [-1, 1])   # b
Vc = wash(7, x**2 + 3, x, -2, 2); print(simplify(Vc - 576*pi/5) == 0, simplify(pappus_h(4, x**2, -2, 2, -3) - Vc) == 0)  # c
Vd = wash(5 - y**2, 1, y, 0, 2); print(simplify(Vd - 416*pi/15) == 0, simplify(pappus_v(sqrt(x), 0, 0, 4, 5) - Vd) == 0)  # d
Ve = wash(2 - y, 2 - sqrt(y), y, 0, 1); print(simplify(Ve - pi/2) == 0, simplify(pappus_v(x, x**2, 0, 1, 2) - Ve) == 0)   # e
Vf = wash(6 - x**2, 2, x, -2, 2); print(simplify(Vf - 384*pi/5) == 0, simplify(pappus_h(4 - x**2, 0, -2, 2, -2) - Vf) == 0)  # f
Vg = wash(1 + sin(x), 1, x, 0, pi); print(simplify(Vg - (4*pi + pi**2/2)) == 0, round(float(Vg), 2) == 17.50,
      simplify(pappus_h(sin(x), 0, 0, pi, -1) - Vg) == 0)                                                                    # g
Vh1 = wash(2 - x**2, 2 - sqrt(x), x, 0, 1); Vh2 = wash(sqrt(y) + 1, y**2 + 1, y, 0, 1)
print(simplify(Vh1 - 31*pi/30) == 0, simplify(pappus_h(sqrt(x), x**2, 0, 1, 2) - Vh1) == 0,
      simplify(Vh2 - 29*pi/30) == 0, simplify(pappus_v(sqrt(x), x**2, 0, 1, -1) - Vh2) == 0)                                          # h
