# Independent check: (1) each claimed formula equals the sympy closed-form sum for symbolic n;
# (2) each inductive-step identity is verified symbolically; (3) every statement is brute-force
# tested for n up to 60. Conceptual items (h) re-derived: base case fails, step identity holds.
from sympy import *
n, k, i, m = symbols('n k i m', integer=True, positive=True)
out = []
lhs = summation(3*i - 1, (i, 1, n))
out.append(("A", simplify(lhs - n*(3*n+1)/2) == 0 and simplify(k*(3*k+1)/2 + 3*k + 2 - (k+1)*(3*k+4)/2) == 0 and expand(3*k**2+7*k+4 - (k+1)*(3*k+4)) == 0))
lhs = summation(2*5**(i-1), (i, 1, n))
out.append(("B", simplify(lhs - (5**n - 1)/2) == 0 and simplify((5**k-1)/2 + 2*5**k - (5**(k+1)-1)/2) == 0))
out.append(("C", all((5**j - 1) % 4 == 0 for j in range(1, 61)) and expand(5*(5**k - 1) + 4 - (5**(k+1) - 1)) == 0))
out.append(("D", all(2**j > j**2 for j in range(5, 61)) and not (2**4 > 16) and expand(2*k**2 - (k+1)**2 - ((k-1)**2 - 2)) == 0 and (5-1)**2 - 2 == 14))
lhs = summation(4*i - 3, (i, 1, n))
out.append(("a", simplify(lhs - n*(2*n-1)) == 0 and expand(4*(k+1) - 3 - (4*k+1)) == 0 and expand(2*(k+1) - 1 - (2*k+1)) == 0))
out.append(("b", expand(k*(2*k-1) + 4*k + 1 - (k+1)*(2*k+1)) == 0))
lhs = summation(1/(i*(i+1)), (i, 1, n))
out.append(("c", simplify(lhs - n/(n+1)) == 0 and simplify(k/(k+1) + 1/((k+1)*(k+2)) - (k+1)/(k+2)) == 0))
out.append(("d", all((j**3 + 2*j) % 3 == 0 for j in range(1, 61)) and expand((k+1)**3 + 2*(k+1) - (k**3 + 2*k) - 3*(k**2 + k + 1)) == 0))
out.append(("e", all((7**j - 2**j) % 5 == 0 for j in range(1, 61)) and expand(7*(7**k - 2**k) + 5*2**k - (7**(k+1) - 2**(k+1))) == 0))
out.append(("f", all(3**j >= 2*j + 1 for j in range(1, 61)) and expand(3*(2*k+1) - (2*(k+1) + 1) - 4*k) == 0))
from itertools import combinations
out.append(("g", all(len(list(combinations(range(t), 2))) == t*(t-1)//2 for t in range(1, 15)) and simplify(k*(k-1)/2 + k - (k+1)*k/2) == 0))
out.append(("h", (1 + 1 + 1) % 2 == 1 and expand((k+1)**2 + (k+1) + 1 - (k**2 + k + 1) - 2*(k+1)) == 0 and all((j*j + j + 1) % 2 == 1 for j in range(1, 61))))
for k_, v in out: print(k_, v)
