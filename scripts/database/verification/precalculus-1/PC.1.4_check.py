"""PC.1.4 checks: first/second differences and AROCs recomputed from each problem."""
from fractions import Fraction as F
import sympy as sp

x, a_, b_, c_, k = sp.symbols('x a b c k')

def d(seq):
    return [seq[i+1] - seq[i] for i in range(len(seq) - 1)]

out = []
# Key idea: general quadratic, step k: second difference 2 a k^2; AROC over [x, x+k] = a(2x+k)+b
q = a_*x**2 + b_*x + c_
fd = [sp.expand(q.subs(x, x + (i+1)*k) - q.subs(x, x + i*k)) for i in range(3)]
sd = [sp.expand(fd[i+1] - fd[i]) for i in range(2)]
out.append(("general: second differences = 2ak^2", all(sp.simplify(s - 2*a_*k**2) == 0 for s in sd)))
aroc = sp.simplify((q.subs(x, x + k) - q) / k)
out.append(("general: AROC[x,x+k] = 2a(x+k/2) + b", sp.simplify(aroc - (2*a_*(x + k/2) + b_)) == 0))
out.append(("general: consecutive AROCs differ by 2ak", sp.simplify(aroc.subs(x, x + k) - aroc - 2*a_*k) == 0))
lin = a_*x + b_
out.append(("linear: first differences a*k", sp.simplify(lin.subs(x, x + k) - lin - a_*k) == 0))

# Example A
C = [35, 41, 47, 53]; X = [2, 4, 6, 8]
out.append(("A diffs 6 const, rate 3/GB, C=3x+29", d(C) == [6, 6, 6] and all(3*xx + 29 == cc for xx, cc in zip(X, C))))
# Example B
f = 2*x**2 - 3*x + 1
v = [f.subs(x, i) for i in range(5)]
out.append(("B values 1,0,3,10,21", v == [1, 0, 3, 10, 21]))
out.append(("B first -1,3,7,11; second 4,4,4", d(v) == [-1, 3, 7, 11] and d(d(v)) == [4, 4, 4]))
out.append(("B AROC[x,x+1] = 4x - 1; at midpoint m: 4m - 3", sp.simplify(f.subs(x, x + 1) - f - (4*x - 1)) == 0))
out.append(("B AROC[4,5] = 15", f.subs(x, 5) - f.subs(x, 4) == 15))
# Example C
X = [-2, 0, 2, 4, 6]; Y = [14, 2, -2, 2, 14]
out.append(("C first -12,-4,4,12; second 8", d(Y) == [-12, -4, 4, 12] and d(d(Y)) == [8, 8, 8]))
out.append(("C a = 8/(2*2^2) = 1", F(8, 2*2**2) == 1))
g = (x - 2)**2 - 2
out.append(("C y=(x-2)^2-2 = x^2-4x+2 matches table", all(g.subs(x, xx) == yy for xx, yy in zip(X, Y)) and sp.expand(g) == x**2 - 4*x + 2))
# Example D
hgt = -sp.Rational(49, 10)*x**2 + 20*x + sp.Rational(3, 2)
hv = [hgt.subs(x, i) for i in range(5)]
out.append(("D heights 1.5,16.6,21.9,17.4,3.1", hv == [sp.Rational(3, 2), sp.Rational(166, 10), sp.Rational(219, 10), sp.Rational(174, 10), sp.Rational(31, 10)]))
out.append(("D AROCs 15.1,5.3,-4.5,-14.3", d(hv) == [sp.Rational(151, 10), sp.Rational(53, 10), sp.Rational(-45, 10), sp.Rational(-143, 10)]))
out.append(("D second -9.8", all(s == sp.Rational(-98, 10) for s in d(d(hv)))))

# Practice
Y = [7, 4, 1, -2, -5]
out.append(("(a) linear rate -3, y = -3x + 10", d(Y) == [-3]*4 and all(-3*xx + 10 == yy for xx, yy in zip(range(1, 6), Y))))
Y = [3, 4, 7, 12, 19]
out.append(("(b) first 1,3,5,7 second 2 -> a=1, y=x^2+3", d(Y) == [1, 3, 5, 7] and d(d(Y)) == [2, 2, 2] and all(xx**2 + 3 == yy for xx, yy in zip(range(5), Y))))
Y = [2, 6, 18, 54, 162]
out.append(("(c) first 4,12,36,108; second 8,24,72 -> neither", d(Y) == [4, 12, 36, 108] and d(d(Y)) == [8, 24, 72]))
out.append(("(c) ratio 3 each step", all(F(Y[i+1], Y[i]) == 3 for i in range(4))))
f = -3*x**2 + 12*x
v = [f.subs(x, i) for i in range(5)]
out.append(("(d) values 0,9,12,9,0; AROCs 9,3,-3,-9; change -6 = 2a", v == [0, 9, 12, 9, 0] and d(v) == [9, 3, -3, -9] and d(d(v)) == [-6]*3))
X = [0, 3, 6, 9, 12]; Y = [5, 14, 41, 86, 149]
out.append(("(e) first 9,27,45,63; second 18; a = 18/(2*9) = 1; y = x^2 + 5",
            d(Y) == [9, 27, 45, 63] and d(d(Y)) == [18]*3 and F(18, 18) == 1 and all(xx**2 + 5 == yy for xx, yy in zip(X, Y))))
ar = [5, 2, -1]
nxt = [ar[-1] - 3*(i+1) for i in range(3)]
out.append(("(f) AROCs continue -4,-7,-10; [3,4]=-4, [5,6]=-10; a=-3/2", nxt == [-4, -7, -10] and F(-3, 2) == F(-3, 2*1)))
# confirm with an actual quadratic having those AROCs: f = -1.5x^2 + 6.5x (AROC[0,1] = -1.5+6.5 = 5)
fq = -sp.Rational(3, 2)*x**2 + sp.Rational(13, 2)*x
out.append(("(f) example quadratic reproduces 5,2,-1,-4,-7,-10", [fq.subs(x, i+1) - fq.subs(x, i) for i in range(6)] == [5, 2, -1, -4, -7, -10]))
D = [F(0), F(6, 10), F(24, 10), F(54, 10), F(96, 10)]
out.append(("(g) first .6 1.8 3.0 4.2; second 1.2; d=0.6t^2", d(D) == [F(6, 10), F(18, 10), F(3), F(42, 10)] and d(d(D)) == [F(12, 10)]*3
            and all(F(6, 10)*tt**2 == dd for tt, dd in zip(range(5), D))))
S = [120, 151, 178, 199, 216]
out.append(("(h) first 31,27,21,17; second -4,-6,-4", d(S) == [31, 27, 21, 17] and d(d(S)) == [-4, -6, -4]))
out.append(("(h) mean second difference -14/3 ~ -4.7", F(sum(d(d(S))), 3) == F(-14, 3)))

for name, ok in out:
    print(ok, name)
vt = sp.Rational(-20, 1) / (2*sp.Rational(-49, 10))
print(abs(float(vt) - 2.04) < 0.005 and 2 < vt < 3, "D vertex t = 20/9.8 ~ 2.04 in (2,3) and in (1,3)")
