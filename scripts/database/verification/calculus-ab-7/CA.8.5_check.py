from sympy import *
x, y = symbols('x y', real=True)
def area_y(R, L, c, d):
    zs = sorted(set([z for z in solve(Eq(R, L), y) if z.is_real and c < z < d]))
    pts = [c] + zs + [d]
    return sum(abs(integrate(R - L, (y, pts[i], pts[i+1]))) for i in range(len(pts)-1))
# Example A
print(sorted(solve(Eq(y**2, y + 2), y)) == [-1, 2], area_y(y + 2, y**2, -1, 2) == Rational(9, 2))
print(integrate(2*sqrt(x), (x, 0, 1)) + integrate(sqrt(x) - x + 2, (x, 1, 4)) == Rational(9, 2))
# Example B
print(integrate(exp(y), (y, 0, 2)) == exp(2) - 1, simplify(2 + integrate(2 - log(x), (x, 1, exp(2))) - (exp(2) - 1)) == 0)
# Example C
print(integrate(6 - y - sqrt(y), (y, 0, 4)) == Rational(32, 3))
# Practice
print(area_y(9 - y**2, 0, -3, 3) == 36)                                   # a
print(area_y(2*y + 3, y**2, -1, 3) == Rational(32, 3))                    # b
print(sorted(solve(Eq(y**2 - 4*y, 2*y - y**2), y)) == [0, 3], area_y(2*y - y**2, y**2 - 4*y, 0, 3) == 9)  # c
print(integrate(cbrt(y), (y, 0, 8)) == 12, integrate(8 - x**3, (x, 0, 2)) == 12)   # d
print(area_y(4*y - y**2, y, 0, 3) == Rational(9, 2))                       # e
print(integrate(y + 6 - y**2, (y, 0, 3)) == Rational(27, 2),
      integrate(sqrt(x), (x, 0, 6)) + integrate(sqrt(x) - (x - 6), (x, 6, 9)) == Rational(27, 2))  # f
print(sorted(solve(Eq(y**3, 4*y), y)) == [-2, 0, 2], area_y(4*y, y**3, -2, 2) == 8)  # g
ys = [0, 100, 200, 300, 400]; w = [0, 150, 210, 180, 0]
print(sum(Rational(ys[i+1]-ys[i], 2)*(w[i]+w[i+1]) for i in range(4)) == 54000)     # h
