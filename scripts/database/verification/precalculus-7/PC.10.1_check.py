# Independent check: sympy apart() recomputes each decomposition from the problem statement;
# compare with the stated answers by simplification of the difference.
from sympy import *
x, k = symbols('x k')
def same(expr, ans): return simplify(apart(expr, x) - ans) == 0 and simplify(expr - ans) == 0
out = []
out.append(("A", same((3*x+14)/(x**2+x-6), -1/(x+3) + 4/(x-2))))
out.append(("B", same((2*x**2+11*x+12)/((x+1)*(x+2)**2), 3/(x+1) - 1/(x+2) + 2/(x+2)**2)))
out.append(("C", same((3*x**2-4*x+11)/((x-1)*(x**2+4)), 2/(x-1) + (x-3)/(x**2+4))))
q, r = div(x**3+2*x**2-2*x+5, x**2+x-2, x)
out.append(("D", q == x+1 and r == -x+7 and same((x**3+2*x**2-2*x+5)/(x**2+x-2), x+1 - 3/(x+2) + 2/(x-1))))
out.append(("a", same((x+22)/((x-2)*(x+4)), 4/(x-2) - 3/(x+4))))
out.append(("b", same((11*x-1)/(2*x**2+x-1), 3/(2*x-1) + 4/(x+1))))
out.append(("c", same((x**2+10*x+8)/(x**3-4*x), -2/x + 4/(x-2) - 1/(x+2))))
out.append(("d", same((5*x**2-7*x+4)/(x*(x-1)**2), 4/x + 1/(x-1) + 2/(x-1)**2)))
out.append(("e", same((2*x**2+3*x+13)/((x+2)*(x**2+x+3)), 3/(x+2) + (-x+2)/(x**2+x+3)) and discriminant(x**2+x+3) < 0))
q, r = div(2*x**3-x**2+2*x+3, x**2-1, x)
out.append(("f", q == 2*x-1 and r == 4*x+2 and same((2*x**3-x**2+2*x+3)/(x**2-1), 2*x-1 + 3/(x-1) + 1/(x+1))))
# (g): form has terms for (x-3), (x-3)^2, (x^2+2), (x^2+2)^2 -> 1+1+2+2 = 6 constants = degree of denominator
A,B,C,D,E,F = symbols('A B C D E F')
form = A/(x-3) + B/(x-3)**2 + (C*x+D)/(x**2+2) + (E*x+F)/(x**2+2)**2
num = expand(simplify(form*(x-3)**2*(x**2+2)**2))
sol = solve(Poly(num - (x**3+5), x).coeffs(), [A,B,C,D,E,F])
out.append(("g", len(sol) == 6 and degree((x-3)**2*(x**2+2)**2, x) == 6 and simplify(form.subs(sol) - (x**3+5)/((x-3)**2*(x**2+2)**2)) == 0))
out.append(("h", summation(1/(k*(k+1)), (k, 1, 99)) == Rational(99,100) and apart(1/(x*(x+1)), x) == 1/x - 1/(x+1)))
for k_, v in out: print(k_, v)
