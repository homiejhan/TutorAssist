"""A1.2.4 Solving for a Variable — re-solve each literal equation with sympy and compare."""
from sympy import symbols, Eq, solve, simplify, pi, Rational as R

A, b, h, a, x, c, I, V, Rr, y, S, r, l, w, m, t, d, C, F, b1, b2, P = symbols('A b h a x c I V R y S r l w m t d C F b1 b2 P')

def same(expr, target):
    return simplify(expr - target) == 0

# Example A
print(same(solve(Eq(A, R(1,2)*b*h), h)[0], 2*A/b) and (2*A/b).subs({A: 36, b: 9}) == 8 and R(1,2)*9*8 == 36)
# Example B
print(same(solve(Eq(a*x + b, c), x)[0], (c - b)/a) and ((c - b)/a).subs({a: 3, b: 5, c: 20}) == 5)
# Example C
print(same(solve(Eq(I, V/Rr), Rr)[0], V/I) and (V/I).subs({V: 12, I: 3}) == 4)
print(same(solve(Eq(a, (x + y)/2), y)[0], 2*a - x) and (2*a - x).subs({a: 7, x: 4}) == 10)
# Example D
hD = solve(Eq(S, 2*pi*r*h + 2*pi*r**2), h)[0]
print(same(hD, (S - 2*pi*r**2)/(2*pi*r)) and simplify(2*pi*r*hD + 2*pi*r**2 - S) == 0)
# Practice
print(same(solve(Eq(V, l*w*h), w)[0], V/(l*h)) and (V/(l*h)).subs({V: 24, l: 2, h: 4}) == 3)
print(same(solve(Eq(y, m*x + b), x)[0], (y - b)/m) and ((y - b)/m).subs({y: 7, b: 1, m: 2}) == 3)
print(same(solve(Eq(P, 2*l + 2*w), l)[0], (P - 2*w)/2) and ((P - 2*w)/2).subs({P: 16, w: 3}) == 5)
print(same(solve(Eq(t, d/r), r)[0], d/t) and (d/t).subs({d: 100, t: 2}) == 50)
print(same(solve(Eq(C, R(5,9)*(F - 32)), F)[0], R(9,5)*C + 32) and (R(9,5)*C + 32).subs(C, 100) == 212 and R(5,9)*(212 - 32) == 100)
print(same(solve(Eq(A, R(1,2)*h*(b1 + b2)), b1)[0], 2*A/h - b2) and (2*A/h - b2).subs({A: 16, h: 4, b2: 5}) == 3 and R(1,2)*4*(3+5) == 16)
print(same(solve(Eq(3*x - 2*y, 12), y)[0], R(3,2)*x - 6) and same((3*x - 12)/2, R(3,2)*x - 6) and (R(3,2)*x - 6).subs(x, 4) == 0)
tH = solve(Eq(I, P*r*t), t)[0]
print(same(tH, I/(P*r)) and tH.subs({I: 320, P: 2000, r: R('0.04')}) == 4 and 2000*R('0.04')*4 == 320)
