# Independent check: for each ellipse F(x,y)=0, center from grad F = 0, vertices from the
# axis lines through the center, foci verified by the sum-of-distances definition.
from sympy import *
x, y = symbols('x y', real=True)
def analyze(F):
    F = expand(F)
    s = solve([diff(F, x), diff(F, y)], [x, y]); h, k = s[x], s[y]
    xs = sorted(solve(F.subs(y, k), x)); ys = sorted(solve(F.subs(x, h), y))
    ax, ay = (xs[1]-xs[0])/2, (ys[1]-ys[0])/2
    if ax > ay:
        a, b = ax, ay; c = sqrt(a**2-b**2); foci = [(h-c, k), (h+c, k)]; verts = [(xs[0], k), (xs[1], k)]
    else:
        a, b = ay, ax; c = sqrt(a**2-b**2); foci = [(h, k-c), (h, k+c)]; verts = [(h, ys[0]), (h, ys[1])]
    # definition check at a generic point of the ellipse
    px = h + Rational(1,3)*ax
    py = [r for r in solve(F.subs(x, px), y)][0]
    d = lambda P, Q: sqrt((P[0]-Q[0])**2 + (P[1]-Q[1])**2)
    defok = simplify(d((px,py),foci[0]) + d((px,py),foci[1]) - 2*a) == 0
    return dict(center=(h,k), a=a, b=b, c=simplify(c), e=simplify(c/a), foci=[tuple(map(simplify,f)) for f in foci], verts=verts, ok=defok)
S = lambda F: [tuple(map(nsimplify, f)) for f in F]
out = []
r = analyze((x+2)**2/25 + (y-1)**2/9 - 1)
out.append(("A", r['center']==(-2,1) and r['a']==5 and r['b']==3 and set(r['foci'])=={(-6,1),(2,1)} and r['e']==Rational(4,5) and r['ok']))
r = analyze(4*x**2 + y**2 - 16*x + 6*y + 9)
out.append(("B", r['center']==(2,-3) and r['a']==4 and r['b']==2 and set(r['verts'])=={(2,1),(2,-7)} and set(r['foci'])=={(2,-3-2*sqrt(3)),(2,-3+2*sqrt(3))} and r['e']==sqrt(3)/2 and r['ok']))
Fb = 4*x**2 + y**2 - 16*x + 6*y + 9
out.append(("B graph: implicit form = general form; marked vertices/minor ends on it", expand(16*((x-2)**2/4 + (y+3)**2/16 - 1) - Fb) == 0
            and all(Fb.subs({x: p, y: q}) == 0 for p, q in [(2, 1), (2, -7), (0, -3), (4, -3)])))
r = analyze((x-4)**2/25 + (y-4)**2/16 - 1)
out.append(("C", set(r['verts'])=={(-1,4),(9,4)} and r['e']==Rational(3,5) and set(r['foci'])=={(1,4),(7,4)}))
r = analyze((x+3)**2/25 + y**2/16 - 1)
xs = [v[0] for v in r['verts']]
out.append(("D", (0,0) in r['foci'] and min(abs(v) for v in xs)==2 and max(abs(v) for v in xs)==8 and r['e']==Rational(3,5)))
r = analyze((x-3)**2/16 + (y+1)**2/4 - 1)
out.append(("a", r['center']==(3,-1) and set(r['verts'])=={(-1,-1),(7,-1)} and set(r['foci'])=={(3-2*sqrt(3),-1),(3+2*sqrt(3),-1)} and r['e']==sqrt(3)/2 and r['ok']))
r = analyze((x+4)**2/9 + (y-2)**2/25 - 1)
out.append(("b", r['center']==(-4,2) and set(r['verts'])=={(-4,7),(-4,-3)} and set(r['foci'])=={(-4,6),(-4,-2)} and r['e']==Rational(4,5)))
r = analyze(x**2 + 4*y**2 + 6*x - 8*y - 3)
out.append(("c", r['center']==(-3,1) and r['a']==4 and r['b']==2 and set(r['verts'])=={(-7,1),(1,1)} and set(r['foci'])=={(-3-2*sqrt(3),1),(-3+2*sqrt(3),1)} and r['ok']))
r = analyze(9*x**2 + 4*y**2 - 36*x + 40*y + 100)
out.append(("d", r['center']==(2,-5) and r['a']==3 and r['b']==2 and set(r['foci'])=={(2,-5-sqrt(5)),(2,-5+sqrt(5))} and r['e']==sqrt(5)/3 and r['ok']))
r = analyze((x-2)**2/25 + (y-3)**2/9 - 1)
out.append(("e", set(r['foci'])=={(-2,3),(6,3)} and set(r['verts'])=={(-3,3),(7,3)}))
r = analyze((x-1)**2/20 + (y+2)**2/36 - 1)
out.append(("f", r['center']==(1,-2) and 2*r['a']==12 and r['e']==Rational(2,3) and r['verts'][0][0]==1))
r1 = analyze(x**2/49 + y**2/48 - 1); r2 = analyze((x-1)**2/25 + (y+3)**2/9 - 1)
out.append(("g", r1['e']==Rational(1,7) and r2['e']==Rational(4,5) and r1['e'] < r2['e']))
r = analyze((x-25)**2/625 + (y-15)**2/225 - 1)
xs = sorted(v[0] for v in r['verts']); 
ys = sorted(solve(((x-25)**2/625 + (y-15)**2/225 - 1).subs(x,25), y))
out.append(("h", xs==[0,50] and ys==[0,30] and set(r['foci'])=={(5,15),(45,15)} and r['foci'][1][0]-r['foci'][0][0]==40))
for k_, v in out: print(k_, v)
