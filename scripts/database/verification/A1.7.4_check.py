"""A1.7.4 Rational Exponents — recompute every example and answer-key value (sympy exact)."""
from sympy import symbols, Rational as Q, Integer, root, simplify, sqrt, Abs
x, y, a, b = symbols("x y a b", positive=True)


def same(e1, e2):
    return simplify(e1 - e2) == 0


R = []
# Key idea
R.append(("key 8^(2/3)=4", Integer(8)**Q(2, 3) == 4))
R.append(("key x^(1/3) x^(2/3)", same(x**Q(1, 3)*x**Q(2, 3), x)))
R.append(("key (x^(1/2))^4", same((x**Q(1, 2))**4, x**2)))
R.append(("key (x^6y^3)^(1/3)", same((x**6*y**3)**Q(1, 3), x**2*y)))
# Example A
R.append(("Ex A 125^(1/3)=5", Integer(125)**Q(1, 3) == 5))
R.append(("Ex A 81^(1/4)=3", Integer(81)**Q(1, 4) == 3))
R.append(("Ex A 32^(1/5)+49^(1/2)=9", Integer(32)**Q(1, 5) + Integer(49)**Q(1, 2) == 9))
R.append(("Ex A checks", 5**3 == 125 and 3**4 == 81 and 2**5 == 32 and 7**2 == 49))
# Example B
R.append(("Ex B 8^(2/3)=4 both ways", Integer(8)**Q(2, 3) == 4 and root(64, 3) == 4))
R.append(("Ex B 16^(3/4)=8", Integer(16)**Q(3, 4) == 8))
R.append(("Ex B 27^(4/3)=81", Integer(27)**Q(4, 3) == 81))
R.append(("Ex B 4^(5/2)=32", Integer(4)**Q(5, 2) == 32))
R.append(("Ex B check (8^(2/3))^3=64", (Integer(8)**Q(2, 3))**3 == 64 and 4**3 == 64))
# Example C
R.append(("Ex C cbrt(x^6y^3)", same(root(x**6*y**3, 3), x**2*y)))
R.append(("Ex C (a^8b^2)^(1/2) b", same((a**8*b**2)**Q(1, 2)*b, a**4*b**2)))
R.append(("Ex C x^(1/3)x^(2/3)", same(x**Q(1, 3)*x**Q(2, 3), x)))
R.append(("Ex C (16x^4)^(1/4)", same((16*x**4)**Q(1, 4), 2*x)))
# Example D
R.append(("Ex D 4^(3/2)=8", Integer(4)**Q(3, 2) == 8 and 8**2 == 4**3))
# Common mistakes
R.append(("mistake 16^(1/2)=4", Integer(16)**Q(1, 2) == 4))
R.append(("mistake 27^4=531441", 27**4 == 531441))
R.append(("mistake 8^(-2/3)=1/4", Integer(8)**Q(-2, 3) == Q(1, 4)))
# Practice
R.append(("(a) 4", Integer(64)**Q(1, 3) == 4))
R.append(("(b) 12", Integer(16)**Q(1, 4) + Integer(100)**Q(1, 2) == 12))
R.append(("(c) 9", Integer(27)**Q(2, 3) == 9))
R.append(("(d) 8", Integer(32)**Q(3, 5) == 8))
R.append(("(e) 243", Integer(9)**Q(5, 2) == 243))
R.append(("(f) x^2 y", same(root(x**8*y**4, 4), x**2*y)))
R.append(("(g) 5a^3", same((25*a**6)**Q(1, 2), 5*a**3)))
R.append(("(h) 150", 6*Integer(125)**Q(2, 3) == 150 and Integer(125)**Q(1, 3) == 5 and 6*5*5 == 150))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
