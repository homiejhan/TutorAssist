# Independent check: center from grad F = 0; vertices from the transverse line through the center;
# asymptotes from the quadratic part of F (lines through center along which the top-degree terms vanish);
# foci verified with the difference-of-distances definition at a generic point.
from sympy import *
x, y = symbols('x y', real=True)
def analyze(F):
    F = expand(F)
    s = solve([diff(F, x), diff(F, y)], [x, y]); h, k = s[x], s[y]
    xs = sorted(solve(F.subs(y, k), x)); ys = sorted(solve(F.subs(x, h), y))
    if xs:
        a = (xs[1]-xs[0])/2; verts = [(xs[0], k), (xs[1], k)]; horiz = True
    else:
        a = (ys[1]-ys[0])/2; verts = [(h, ys[0]), (h, ys[1])]; horiz = False
    A = F.coeff(x, 2); C = F.coeff(y, 2)
    slopes = set(solve(A + C*symbols('m')**2, symbols('m')))  # direction (1, m) kills x^2, y^2 terms
    # c from the definition: find c making |d1 - d2| = 2a at a generic point
    if horiz:
        px = xs[1] + 2; py = [r for r in solve(F.subs(x, px), y) if r.is_real][0]
    else:
        py = ys[1] + 2; px = [r for r in solve(F.subs(y, py), x) if r.is_real][0]
    cc = symbols('cc', positive=True)
    if horiz: f1, f2 = (h-cc, k), (h+cc, k)
    else: f1, f2 = (h, k-cc), (h, k+cc)
    d = lambda P, Q: sqrt((P[0]-Q[0])**2 + (P[1]-Q[1])**2)
    csol = nsolve(d((px,py),f1) - d((px,py),f2) - (2*a if (px-h if horiz else py-k) > 0 else -2*a), cc, float(2*a))
    return dict(center=(h,k), a=a, verts=set(verts), slopes=slopes, c=csol, e=csol/a, horiz=horiz)
def close(u, v): return abs(float(u) - float(v)) < 1e-9
out = []
r = analyze((x-1)**2/9 - (y+2)**2/16 - 1)
out.append(("A", r['center']==(1,-2) and r['verts']=={(-2,-2),(4,-2)} and r['slopes']=={Rational(4,3),-Rational(4,3)} and close(r['c'],5) and close(r['e'],Rational(5,3))))
r = analyze(-4*x**2 + 9*y**2 - 16*x - 54*y + 29)
out.append(("B", r['center']==(-2,3) and r['verts']=={(-2,5),(-2,1)} and r['slopes']=={Rational(2,3),-Rational(2,3)} and close(r['c'],sqrt(13)) and close(r['e'], sqrt(13)/2) and (-4*x**2 + 9*y**2 - 16*x - 54*y + 29).subs({x:-2,y:5})==0))
r = analyze((x-2)**2/16 - (y-1)**2/9 - 1)
out.append(("C", r['center']==(2,1) and close(r['c'],5) and close(r['e'],Rational(5,4)) and r['slopes']=={Rational(3,4),-Rational(3,4)}))
F = (x-100)**2/3600 - y**2/6400 - 1
r = analyze(F)
sol = [v for v in solve(F.subs(y,60), x) if v > 100]
dA = sqrt(sol[0]**2+60**2); dB = sqrt((sol[0]-200)**2+60**2)
out.append(("D", r['center']==(100,0) and close(r['c'],100) and sol==[175] and dA-dB==120))
r = analyze((x+3)**2/16 - (y-1)**2/9 - 1)
out.append(("a", r['center']==(-3,1) and r['verts']=={(-7,1),(1,1)} and close(r['c'],5) and r['slopes']=={Rational(3,4),-Rational(3,4)} and close(r['e'],Rational(5,4))))
r = analyze((y+2)**2/25 - (x-4)**2/144 - 1)
out.append(("b", r['center']==(4,-2) and r['verts']=={(4,3),(4,-7)} and close(r['c'],13) and r['slopes']=={Rational(5,12),-Rational(5,12)} and close(r['e'],Rational(13,5))))
r = analyze(x**2 - 4*y**2 - 2*x - 16*y - 19)
out.append(("c", r['center']==(1,-2) and r['verts']=={(-1,-2),(3,-2)} and close(r['c'],sqrt(5)) and r['slopes']=={Rational(1,2),-Rational(1,2)}))
r = analyze(4*x**2 - 9*y**2 + 8*x + 54*y - 41)
out.append(("d", (not r['horiz']) and r['center']==(-1,3) and r['verts']=={(-1,5),(-1,1)} and close(r['c'],sqrt(13))))
r = analyze((y+2)**2/16 - (x+1)**2/9 - 1)
out.append(("e", r['verts']=={(-1,2),(-1,-6)} and close(r['c'],5) and r['center']==(-1,-2)))
r = analyze((x-2)**2/9 - (y+1)**2/36 - 1)
out.append(("f", r['center']==(2,-1) and (5,-1) in r['verts'] and r['slopes']=={2,-2} and close(r['e'],sqrt(5))))
r1 = analyze(x**2/4 - y**2/12 - 1); r2 = analyze(x**2/16 - y**2/9 - 1)
out.append(("g", close(r1['e'],2) and close(r2['e'],Rational(5,4)) and max(r1['slopes']) > max(r2['slopes'])))
F = (x-5)**2/9 - y**2/16 - 1
r = analyze(F)
ys = [v for v in solve(F.subs(x,0), y) if v > 0]
dA = ys[0]; dB = sqrt(100 + ys[0]**2)
out.append(("h", r['center']==(5,0) and close(r['c'],5) and ys==[Rational(16,3)] and simplify(dB-dA)==6))
for k_, v in out: print(k_, v)
