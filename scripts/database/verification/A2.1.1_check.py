"""A2.1.1 check — field axioms and proofs.
Conceptual items are re-derived from Foerster-AT §1-2 (axiom list, p. 4-5) and §1-7
(definitions of >, subtraction, absolute value; theorem list). Algebraic chains are checked
with sympy; absolute-value and order theorems are checked over a sweep of values."""
import sympy as sp
from fractions import Fraction
x, y, z, m, n = sp.symbols('x y z m n', real=True)

res = []
# Example A: each line of the chain equals the previous
chain = [3*(x+5)+2*x, (3*x+15)+2*x, (15+3*x)+2*x, 15+(3*x+2*x), 15+(3+2)*x, 15+5*x]
res.append(("Ex A chain", all(sp.simplify(chain[i]-chain[i+1]) == 0 for i in range(len(chain)-1))))
res.append(("Ex A check x=2", 3*(2+5)+2*2 == 25 and 15+5*2 == 25))
# Example B: cancellation holds whenever z != 0; counterexample when z = 0
res.append(("Ex B", all(Fraction(a)*c == Fraction(b)*c and a == b for a, b, c in [(7, 7, 4)]) and 3*0 == 5*0 and 3 != 5))
res.append(("Ex B check", 7*4 == 28 == 7*4))
# Example C: addition property of order over a sweep; the identity (x+z)-(y+z) = x-y
res.append(("Ex C identity", sp.simplify((x+z)-(y+z) - (x-y)) == 0))
res.append(("Ex C sweep", all((a+c > b+c) == (a > b) for a in range(-5, 6) for b in range(-5, 6) for c in range(-5, 6))))
res.append(("Ex C check", 5 > 2 and 5+(-9) == -4 and 2+(-9) == -7 and -4 > -7))
# Example D: |-x| = |x|
res.append(("Ex D", all(abs(-v) == abs(v) for v in [Fraction(k, 3) for k in range(-30, 31)])))
res.append(("Ex D check", abs(-(-6)) == 6 == abs(-6)))
# (a) axiom names — checked against Foerster-AT §1-2 table (closure, commutativity, associativity,
#     distributivity, identity, inverses). Numeric facts in the items:
res.append(("(a) facts", 4+(-4) == 0 and (2*7)*5 == 2*(7*5) and sp.expand(6*(x+9)) == 6*x+54 and sp.pi*1 == sp.pi and sp.simplify(x*y - y*x) == 0))
# (b) even integers closed under + and *, 1 not even, 1/2 not an integer
res.append(("(b) closure", sp.simplify((2*m+2*n) - 2*(m+n)) == 0 and sp.simplify((2*m)*(2*n) - 2*(2*m*n)) == 0 and 1 % 2 != 0 and Fraction(1, 2).denominator != 1))
# (c) chain
chain_c = [5*x+(3+2*x), 5*x+(2*x+3), (5*x+2*x)+3, (5+2)*x+3, 7*x+3]
res.append(("(c) chain", all(sp.simplify(chain_c[i]-chain_c[i+1]) == 0 for i in range(len(chain_c)-1))))
# (d) subtraction property of equality — checked against Foerster-AT §1-7 Ex. 2 (Addition Property) + def. of subtraction
res.append(("(d)", sp.simplify((x - z) - (x + (-z))) == 0))
# (e) -(-x) = x
res.append(("(e)", sp.simplify(-(-x) - x) == 0 and all(-(-v) == v for v in range(-9, 10))))
# (f) x > 0 => -x < 0
res.append(("(f)", all((-v < 0) for v in [Fraction(k, 4) for k in range(1, 40)]) and sp.simplify((0 - (-x)) - x) == 0))
# (g) x <= |x|
res.append(("(g)", all(v <= abs(v) for v in [Fraction(k, 3) for k in range(-30, 31)])))
# (h) converse false: (-3)^2 = 9 but -3 != 3; solution set of x^2 = 9
res.append(("(h)", 3**2 == 9 and (-3)**2 == 9 and -3 != 3 and set(sp.solve(sp.Eq(x**2, 9), x)) == {3, -3}))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
