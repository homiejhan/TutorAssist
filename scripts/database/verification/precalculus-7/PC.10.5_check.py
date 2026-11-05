# Independent check: exact rationals; T built from the stated percentages; powers, inverses,
# steady states from the nullspace of (T - I) scaled to the total, and a 200-step iteration as a limit check.
from sympy import *
R = Rational
def steady(T, total):
    ns = (T - eye(2)).nullspace()[0]; return ns * total / sum(ns)
def iterate(T, x, n=200):
    for _ in range(n): x = T*x
    return x
out = []
T = Matrix([[R(8,10), R(3,10)],[R(2,10), R(7,10)]]); x0 = Matrix([100, 50])
out.append(("A", T*x0 == Matrix([95, 55]) and all(sum(T[:,j]) == 1 for j in range(2))))
out.append(("B", T**2 == Matrix([[R(7,10), R(45,100)],[R(3,10), R(55,100)]]) and T**2*x0 == Matrix([R(185,2), R(115,2)])))
out.append(("C", T.inv() == Matrix([[R(14,10), -R(6,10)],[-R(4,10), R(16,10)]]) and T.inv()*Matrix([95,55]) == x0))
u = steady(T, 150)
out.append(("D", u == Matrix([90, 60]) and all(abs(float(a - b)) < 1e-9 for a, b in zip(iterate(T, x0), u))))
G = Matrix([[R(9,10), R(1,4)],[R(1,10), R(3,4)]])
out.append(("a", all(sum(G[:,j]) == 1 for j in range(2))))
out.append(("b", G*Matrix([400,600]) == Matrix([510,490]) and G**2*Matrix([400,600]) == Matrix([R(1163,2), R(837,2)])))
T2 = Matrix([[R(6,10), R(1,10)],[R(4,10), R(9,10)]])
out.append(("c", T2**2 == Matrix([[R(4,10), R(15,100)],[R(6,10), R(85,100)]])))
out.append(("d", T2.inv()*Matrix([25,75]) == Matrix([30,70]) and T2.inv() == Matrix([[R(18,10), -R(2,10)],[-R(8,10), R(12,10)]])))
out.append(("e", steady(T2, 100) == Matrix([20, 80])))
out.append(("f", steady(G, 1) == Matrix([R(5,7), R(2,7)])))
ok = lambda M: all(0 <= e <= 1 for e in M) and all(sum(M[:,j]) == 1 for j in range(2))
out.append(("g", ok(Matrix([[R(5,10),R(2,10)],[R(5,10),R(8,10)]])) and not ok(Matrix([[R(7,10),R(4,10)],[R(4,10),R(6,10)]])) and not ok(Matrix([[R(12,10),0],[-R(2,10),1]]))))
S = Matrix([[R(85,100), R(5,100)],[R(15,100), R(95,100)]]); s0 = Matrix([8000, 12000])
out.append(("h", S*s0 == Matrix([7400,12600]) and S**2*s0 == Matrix([6920,13080]) and steady(S, 20000) == Matrix([5000,15000])))
for k_, v in out: print(k_, v)
