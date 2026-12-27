from sympy import symbols, solve_univariate_inequality as sui, Rational as R, S
x = symbols('x', real=True)
def ineq_is(expr, target):   # compare solution sets as sympy relational
    return sui(expr, x, relational=False) == target.as_set() if hasattr(target,'as_set') else sui(expr, x, relational=False) == target
from sympy import Interval, oo
res = []
res.append(sui(x-4 >= -7, x, relational=False) == Interval(-3, oo))                 # A
res.append(sui(R(3,4)*x <= 9, x, relational=False) == Interval(-oo, 12))            # B
res.append(sui(-6*x > 18, x, relational=False) == Interval.open(-oo, -3))           # C1
res.append(sui(x/(-2) <= 4, x, relational=False) == Interval(-8, oo))               # C2
res.append(sui(R(13,4)*x <= 20, x, relational=False) == Interval(-oo, R(80,13)))    # D
res.append(int(20/3.25) == 6 and 3.25*6 == 19.5 and 3.25*7 == 22.75)
res.append(sui(x+6 > 2, x, relational=False) == Interval.open(-4, oo))              # (a)
res.append(sui(x-R(7,2) <= -1, x, relational=False) == Interval(-oo, R(5,2)))       # (b)
res.append(sui(4*x < -28, x, relational=False) == Interval.open(-oo, -7))           # (c)
res.append(sui(x/3 >= -2, x, relational=False) == Interval(-6, oo))                 # (d)
res.append(sui(-5*x >= 35, x, relational=False) == Interval(-oo, -7))               # (e)
res.append(sui(x/(-4) < 2, x, relational=False) == Interval.open(-8, oo))           # (f)
res.append(sui(R(3,5)*x > -6, x, relational=False) == Interval.open(-10, oo))       # (g)
res.append(sui(R(7,2)*x <= 48, x, relational=False) == Interval(-oo, R(96,7)) and int(48/3.5) == 13 and 3.5*13 == 45.5 and 3.5*14 == 49)  # (h)
# mistakes / gold numbers
res.append(sui(4*x < -24, x, relational=False) == Interval.open(-oo, -6) and sui(-4*x < 24, x, relational=False) == Interval.open(-6, oo) and sui(-8*x > 72, x, relational=False) == Interval.open(-oo, -9))
# figure construction
import re
src = open('tutorassist/template/database/pre-algebra/09-equations-and-inequalities/PA.9.5_solving-one-step-inequalities.txt').read()
figs = re.findall(r'\[figure\](.*?)\[/figure\]', src, re.S)
def endpoint(f): return float(re.search(r'point O1 \(([-\d.]+), 0\)', f).group(1))
def is_open(f): return 'hidden' in f
def shade_dir(f):
    m = re.search(r'vector \(([-\d.]+), 0\) to \(([-\d.]+), 0\) \[navy', f)
    return 'right' if float(m.group(2)) > float(m.group(1)) else 'left'
want = [(-3,'right',False),(-3,'left',True),(-4,'right',True),(-7,'left',False)]
res.append([(endpoint(f), shade_dir(f), is_open(f)) for f in figs] == want)
for r in res: print(r)
