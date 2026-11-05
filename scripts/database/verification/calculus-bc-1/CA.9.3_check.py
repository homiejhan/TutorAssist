from sympy import *
t = symbols('t', real=True)
def V(r): return Matrix([diff(c, t) for c in r])
def A(r): return V(V(r))
def speed(r, t0): return simplify(sqrt(sum(c**2 for c in V(r).subs(t, t0))))
# Example A
rA = Matrix([t**3 - 3*t, t**2 + 1])
print(V(rA) == Matrix([3*t**2 - 3, 2*t]), A(rA) == Matrix([6*t, 2]))
print(rA.subs(t, 1) == Matrix([-2, 2]), V(rA).subs(t, 1) == Matrix([0, 2]), A(rA).subs(t, 1) == Matrix([6, 2]), speed(rA, 1) == 2)
print(rA.subs(t, 2) == Matrix([2, 5]), V(rA).subs(t, 2) == Matrix([9, 4]), A(rA).subs(t, 2) == Matrix([12, 2]), speed(rA, 2) == sqrt(97), abs(float(sqrt(97)) - 9.849) < 1e-3)
# graph arrows: v(1) tip (-2,4); a(1) tip (4,4)
print(rA.subs(t, 1) + V(rA).subs(t, 1) == Matrix([-2, 4]), rA.subs(t, 1) + A(rA).subs(t, 1) == Matrix([4, 4]))
# Example B
rB = Matrix([3*cos(2*t), 3*sin(2*t)])
print(simplify(sqrt(sum(c**2 for c in V(rB)))) == 6, simplify(A(rB) + 4*rB) == zeros(2, 1), simplify(sqrt(sum(c**2 for c in A(rB)))) == 12)
# Example C
rC = Matrix([2*t, t**2 - 4*t])
sp2 = expand(sum(c**2 for c in V(rC)))
print(simplify(sp2 - (4 + (2*t - 4)**2)) == 0, solve(diff(sp2, t), t) == [2], sqrt(sp2.subs(t, 2)) == 2, V(rC).subs(t, 2) == Matrix([2, 0]))
# Practice
ra = Matrix([t**2 + 1, 4*t - t**2])
print(V(ra).subs(t, 3) == Matrix([6, -2]), A(ra).subs(t, 3) == Matrix([2, -2]), speed(ra, 3) == 2*sqrt(10))            # a
rb = Matrix([exp(2*t), exp(-t)])
print(V(rb).subs(t, 0) == Matrix([2, -1]), A(rb).subs(t, 0) == Matrix([4, 1]), speed(rb, 0) == sqrt(5))                 # b
rc = Matrix([4*cos(t), 3*sin(t)])
s2 = simplify(sum(c**2 for c in V(rc)))
print(simplify(s2 - (9 + 7*sin(t)**2)) == 0, sqrt(s2.subs(t, pi/2)) == 4, sqrt(s2.subs(t, 0)) == 3,
      rc.subs(t, pi/2) == Matrix([0, 3]), rc.subs(t, 3*pi/2) == Matrix([0, -3]), rc.subs(t, 0) == Matrix([4, 0]), rc.subs(t, pi) == Matrix([-4, 0]))  # c
tp = symbols('tp', positive=True)
rd = Matrix([log(t), t**2])
print(V(rd).subs(t, 1) == Matrix([1, 2]), A(rd).subs(t, 1) == Matrix([-1, 2]), rd.subs(t, 1) == Matrix([0, 1]))         # d
re_ = Matrix([t**2 - 6*t, t**3 - 12*t])
vv = V(re_)
print([s for s in solve(vv[1], t) if s >= 0] == [2], vv.subs(t, 2) == Matrix([-2, 0]), solve(vv[0], t) == [3], vv.subs(t, 3) == Matrix([0, 15]))  # e
rf = Matrix([10*t - t**2, Rational(1, 2)*t**2 + 2])
print(V(rf).subs(t, 4) == Matrix([2, 4]), speed(rf, 4) == 2*sqrt(5), A(rf).subs(t, 4) == Matrix([-2, 1]))               # f
# g: a = 0 for all t  =>  x'' = y'' = 0  =>  x, y linear  =>  v constant  =>  speed constant (true)
xf, yf = Function('xf'), Function('yf')
sx = dsolve(Eq(xf(t).diff(t, 2), 0)).rhs; sy = dsolve(Eq(yf(t).diff(t, 2), 0)).rhs
vg = Matrix([diff(sx, t), diff(sy, t)])
rg = Matrix([2*t + 1, 3 - t])
print(all(diff(c, t) == 0 for c in vg), diff(sum(c**2 for c in vg), t) == 0,
      A(rg) == zeros(2, 1), simplify(sqrt(sum(c**2 for c in V(rg)))) == sqrt(5))                                        # g
