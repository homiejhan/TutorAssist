# Independent check: compositions applied step by step to vectors vs. the stated product matrices;
# inverses checked by A*Ainv = I and by solving A v = w with sympy's linsolve.
from sympy import *
def rot(deg): t = rad(deg); return Matrix([[cos(t), -sin(t)], [sin(t), cos(t)]])
x, y = symbols('x y')
out = []
R = Matrix([[0,-1],[1,0]]); F = Matrix([[1,0],[0,-1]]); v = Matrix([2,1])
out.append(("A", R*(F*v) == Matrix([1,2]) and F*(R*v) == Matrix([-1,-2]) and R*F == Matrix([[0,1],[1,0]]) and F*R == Matrix([[0,-1],[-1,0]])))
out.append(("B", simplify(rot(60)*rot(30) - rot(90)) == zeros(2,2) and rot(90) == Matrix([[0,-1],[1,0]])))
A = Matrix([[3,2],[4,3]]); sol = linsolve((A, Matrix([1,2])), [x, y])
out.append(("C", A.det() == 1 and A.inv() == Matrix([[3,-2],[-4,3]]) and sol == {(-1, 2)}))
A = Matrix([[2,4],[1,2]])
out.append(("D", A.det() == 0 and A*Matrix([2,0]) == Matrix([4,2]) and A*Matrix([0,1]) == Matrix([4,2]) and simplify(A*Matrix([x,y]) - (x+2*y)*Matrix([2,1])) == zeros(2,1)))
A = Matrix([[1,2],[0,1]]); B = Matrix([[2,0],[0,3]]); w = Matrix([1,1])
out.append(("a", B*(A*w) == Matrix([6,3]) and A*(B*w) == Matrix([8,3]) and B*A == Matrix([[2,4],[0,3]]) and A*B == Matrix([[2,6],[0,3]])))
Fy = Matrix([[-1,0],[0,1]]); M = rot(90)*Fy
out.append(("b", M == Matrix([[0,-1],[-1,0]]) and M*Matrix([x,y]) == Matrix([-y,-x])))
out.append(("c", simplify(rot(45)*rot(45) - rot(90)) == zeros(2,2)))
A = Matrix([[5,3],[3,2]]); sol = linsolve((A, Matrix([4,3])), [x, y])
out.append(("d", A.inv() == Matrix([[2,-3],[-3,5]]) and sol == {(-1, 3)}))
A = Matrix([[4,-2],[1,3]])
out.append(("e", A.inv() == Matrix([[3,2],[-1,4]])/14 and A.inv().det() == Rational(1,14)))
k = symbols('k'); M = Matrix([[k,6],[2,3]])
ks = solve(M.det(), k); M4 = M.subs(k, 4)
out.append(("f", ks == [4] and simplify(M4*Matrix([x,y]) - (2*x+3*y)*Matrix([2,1])) == zeros(2,1)))
Rinv = Matrix([[-Rational(1,2), sqrt(3)/2],[-sqrt(3)/2, -Rational(1,2)]])
out.append(("g", simplify(rot(120)*Rinv - eye(2)) == zeros(2,2) and simplify(rot(120).inv() - Rinv) == zeros(2,2) and Matrix([[0,1],[1,0]])**2 == eye(2)))
H = Matrix([[1,Rational(1,2)],[0,1]]); D = 2*eye(2); M = D*H
sol = linsolve((M, Matrix([3,4])), [x, y])
out.append(("h", M == Matrix([[2,1],[0,2]]) and sol == {(Rational(1,2), 2)} and M.det() == 4 and D*(H*Matrix([Rational(1,2),2])) == Matrix([3,4])))
for k_, v_ in out: print(k_, v_)
