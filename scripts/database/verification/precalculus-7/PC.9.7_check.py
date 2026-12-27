# Independent check: sample points of each polar curve, convert to (x, y) and test
# (i) the focus-directrix ratio PF/PD = e for the stated e and directrix, and
# (ii) the stated rectangular equation; vertices from theta = 0, pi/2, pi, 3pi/2.
from sympy import *
th = symbols('theta', real=True)
x, y = symbols('x y', real=True)
def pts(R, thetas):
    P = []
    for v in thetas:
        r = R.subs(th, v)
        if r.is_finite: P.append((simplify(r*cos(v)), simplify(r*sin(v))))
    return P
TH = [Rational(k, 7) for k in range(-20, 21) if k != 0] + [0, pi/2, pi, 3*pi/2]
def ratio_ok(R, e, line):  # line: ('x', d) or ('y', d)
    for X, Y in pts(R, TH):
        PF = sqrt(X**2 + Y**2); PD = abs((X if line[0]=='x' else Y) - line[1])
        if PD == 0 or abs(float(PF/PD) - float(e)) > 1e-9: return False
    return True
def eq_ok(R, F):
    return all(abs(float(F.subs({x: X, y: Y}))) < 1e-9 for X, Y in pts(R, TH))
out = []
R = 12/(4 + 2*cos(th))
out.append(("A", ratio_ok(R, Rational(1,2), ('x', 6)) and eq_ok(R, (x+2)**2/16 + y**2/12 - 1) and pts(R,[0,pi])==[(2,0),(-6,0)]))
R = 6/(2 - 2*sin(th))
out.append(("B", ratio_ok(R, 1, ('y', -3)) and eq_ok(R, x**2 - 9 - 6*y) and pts(R,[3*pi/2])==[(0,-Rational(3,2))] and pts(R,[0,pi])==[(3,0),(-3,0)]))
R = 5/(2 + 3*cos(th))
out.append(("C", ratio_ok(R, Rational(3,2), ('x', Rational(5,3))) and eq_ok(R, (x-3)**2/4 - y**2/5 - 1) and pts(R,[0,pi])==[(1,0),(5,0)]))
R = 32/(5 + 3*cos(th))
d = Rational(32,3)/Rational(3,5) * Rational(3,5) / Rational(3,5)  # ed = 32/5 -> d = (32/5)/(3/5)
out.append(("D", R.subs(th,0)==4 and R.subs(th,pi)==16 and ratio_ok(R, Rational(3,5), ('x', Rational(32,5)/Rational(3,5)))))
R1, R2, R3 = 6/(1 + 2*sin(th)), 10/(4 - 4*cos(th)), 15/(5 + 3*sin(th))
out.append(("a", ratio_ok(R1, 2, ('y', 3)) and ratio_ok(R2, 1, ('x', -Rational(5,2))) and ratio_ok(R3, Rational(3,5), ('y', 5))))
R = 8/(4 - 2*cos(th)); a = Rational(8,3); c = Rational(4,3); b2 = a**2 - c**2
out.append(("b", ratio_ok(R, Rational(1,2), ('x', -4)) and pts(R,[0,pi])==[(4,0),(-Rational(4,3),0)] and eq_ok(R, (x-Rational(4,3))**2/a**2 + y**2/b2 - 1) and sqrt(b2)==4*sqrt(3)/3))
R = 4/(1 + sin(th))
out.append(("c", ratio_ok(R, 1, ('y', 4)) and pts(R,[pi/2])==[(0,2)] and eq_ok(R, x**2 - 16 + 8*y)))
R = 3/(1 - 2*cos(th))
out.append(("d", ratio_ok(R, 2, ('x', -Rational(3,2))) and pts(R,[0,pi])==[(-3,0),(-1,0)] and eq_ok(R, (x+2)**2 - y**2/3 - 1)))
R = 24/(4 - 3*sin(th))
out.append(("e", ratio_ok(R, Rational(3,4), ('y', -8))))
R = 6/(1 + sin(th))
out.append(("f", ratio_ok(R, 1, ('y', 6)) and pts(R,[pi/2])==[(0,3)]))
R = 6/(2 + cos(th))
out.append(("g", R.subs(th,0)==2 and R.subs(th,pi)==6 and ratio_ok(R, Rational(1,2), ('x', 6))))
R = 3/(1 + cos(th))
out.append(("h", R.subs(th,0)==Rational(3,2) and R.subs(th,pi/2)==3 and ratio_ok(R, 1, ('x', 3))))
for k_, v in out: print(k_, v)
