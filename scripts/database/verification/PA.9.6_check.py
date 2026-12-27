from sympy import symbols, solve_univariate_inequality as sui, Rational as R, Interval, oo
x = symbols('x', real=True)
I = lambda e: sui(e, x, relational=False)
res = []
res.append(I(4*x-9 > 7) == Interval.open(4, oo))                       # A
res.append(I(-3*x+5 <= 11) == Interval(-2, oo))                        # B
res.append(not (-3*(-5)+5 <= 11))                                       # B aside
res.append(I(1 >= 7 - x/3) == Interval(18, oo))                        # C
res.append(I(25 + R(1,10)*x <= 40) == Interval(-oo, 150) and 25+0.1*151 == 40.1)   # D
res.append(I(3*x+7 < 22) == Interval.open(-oo, 5))                     # (a)
res.append(I(2*x-5 >= -13) == Interval(-4, oo))                        # (b)
res.append(I(-4*x+3 > 19) == Interval.open(-oo, -4))                   # (c)
res.append(I(x/5-2 <= -1) == Interval(-oo, 5))                         # (d)
res.append(I(6 - x/2 < 10) == Interval.open(-8, oo))                   # (e)
res.append(I(-1 >= 9 + 2*x) == Interval(-oo, -5))                      # (f)
res.append(I(R(1,2)*x + R(9,2) <= 3) == Interval(-oo, -3))             # (g)
res.append(I(12 + R(7,2)*x <= 75) == Interval(-oo, 18))                # (h)
res.append(I(-3*x <= 6) == Interval(-2, oo))                           # gold/mistakes
import re
src = open('tutorassist/template/database/pre-algebra/09-equations-and-inequalities/PA.9.6_solving-two-step-inequalities.txt').read()
figs = re.findall(r'\[figure\](.*?)\[/figure\]', src, re.S)
def endpoint(f): return float(re.search(r'point O1 \(([-\d.]+), 0\)', f).group(1))
def is_open(f): return 'hidden' in f
def shade_dir(f):
    m = re.search(r'vector \(([-\d.]+), 0\) to \(([-\d.]+), 0\) \[navy', f)
    return 'right' if float(m.group(2)) > float(m.group(1)) else 'left'
want = [(4,'right',True),(-2,'right',False),(5,'left',True),(-4,'left',True)]
res.append([(endpoint(f), shade_dir(f), is_open(f)) for f in figs] == want)
for r in res: print(r)
