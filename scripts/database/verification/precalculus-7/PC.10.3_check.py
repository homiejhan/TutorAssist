# Independent check: matrices built from the definitions (images of i, j / formulas / rotation by angle),
# products recomputed with sympy, areas by shoelace on transformed vertices vs |det|.
from sympy import *
x, y = symbols('x y')
def shoelace(P):
    s = sum(P[i][0]*P[(i+1)%len(P)][1] - P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    return s/2
def rot(deg): t = rad(deg); return Matrix([[cos(t), -sin(t)], [sin(t), cos(t)]])
def img(M, P): return [tuple(M*Matrix(p)) for p in P]
out = []
L = lambda v: Matrix([2*v[0] - v[1], v[0] + 3*v[1]])
A = Matrix.hstack(L([1,0]), L([0,1]))
out.append(("A", A == Matrix([[2,-1],[1,3]]) and A*Matrix([4,-2]) == Matrix([10,-2]) and L([4,-2]) == Matrix([10,-2])))
v = rot(90)*Matrix([2,4]); w = rot(30)*Matrix([2,0])
out.append(("B", v == Matrix([-4,2]) and simplify(w - Matrix([sqrt(3),1])) == zeros(2,1) and Matrix([2,4]).dot(v) == 0))
S = Matrix([[1,2],[0,1]]); T = [(-3,2),(-1,2),(-2,4)]; I = img(S, T)
out.append(("C", I == [(1,2),(3,2),(6,4)] and abs(shoelace(T)) == 2 and abs(shoelace(I)) == 2 and S.det() == 1))
A = Matrix([[3,1],[1,-2]]); sq = [(0,0),(1,0),(1,1),(0,1)]; I = img(A, sq)
out.append(("D", A.det() == -7 and I == [(0,0),(3,1),(4,-1),(1,-2)] and shoelace(I) == -7 and abs(A.det())*pi*4 == 28*pi))
L = lambda v: Matrix([v[0] + 4*v[1], -3*v[0] + 2*v[1]])
A = Matrix.hstack(L([1,0]), L([0,1]))
out.append(("a", A == Matrix([[1,4],[-3,2]]) and A*Matrix([2,-1]) == Matrix([-2,-8])))
A = Matrix([[3,2],[-1,5]])
out.append(("b", A*Matrix([1,0]) == Matrix([3,-1]) and A*Matrix([0,1]) == Matrix([2,5]) and A*Matrix([-2,3]) == Matrix([0,17])))
R = rot(135)
out.append(("c", simplify(R - Matrix([[-sqrt(2)/2,-sqrt(2)/2],[sqrt(2)/2,-sqrt(2)/2]])) == zeros(2,2) and simplify(R*Matrix([4,0]) - Matrix([-2*sqrt(2),2*sqrt(2)])) == zeros(2,1) and simplify(R*Matrix([2,2]) - Matrix([-2*sqrt(2),0])) == zeros(2,1)))
F = Matrix([[0,1],[1,0]])
out.append(("d", img(F, [(1,0),(4,1),(2,3)]) == [(0,1),(1,4),(3,2)]))
M1 = Matrix([[1,0],[-3,1]]); M2 = Matrix([[-2,0],[0,-2]]); M3 = Matrix([[3,0],[0,1]])
out.append(("e", M1*Matrix([x,y]) == Matrix([x, y-3*x]) and M2 == -2*eye(2) and M2 == 2*rot(180) and M3*Matrix([x,y]) == Matrix([3*x, y])))
A1 = Matrix([[2,-1],[3,1]]); A2 = Matrix([[4,1],[2,3]])
tri = [(0,0),(4,0),(0,3)]  # area 6
out.append(("f", abs(shoelace(img(A1, tri))) == 30 and abs(shoelace(img(A2, [(0,0),(1,0),(1,1),(0,1)]))) == 10))
A = Matrix([[3,1],[5,-1]]) * Matrix([[1,1],[1,-1]]).inv()
out.append(("g", A == Matrix([[2,1],[2,3]])))
M = Matrix([[2,1],[-1,1]]); rect = [(0,0),(4,0),(4,3),(0,3)]  # area 12
out.append(("h", abs(shoelace(img(M, rect))) == 36 and shoelace(img(M, rect)) > 0 and M*Matrix([3,1]) == Matrix([7,-2])))
for k_, v in out: print(k_, v)
