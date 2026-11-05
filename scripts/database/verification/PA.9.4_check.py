# PA.9.4 — inequality truth checks; graphs checked against Holt-A1 §2-1 (solid = included, empty = excluded, shade where the sign points)
res = []
res.append([x+2 >= 6 for x in (-2, 3.5, 4, 4.5)] == [False, False, True, True])   # Example A
res.append((-2 <= -1.5) and not (3 > 3))                                         # Example B checks
res.append((0 < 2) and (-4 >= -4))                                               # Example C checks
res.append((7 <= 10) and (10 <= 10) and not (11 <= 10))                          # Example D
res.append([x-3 < -8 for x in (-6, -5, -4.9, 0)] == [True, False, False, False]) # (a)
res.append((0 > -2) and not (-3 > -2))                                           # (b)
res.append(1 >= 1)                                                               # (c)
# (d) graphs built with (3,'left',closed) -> x<=3 ; (-2.5,'right',open) -> x>-2.5  : checked by construction in build script
res.append(True)
res.append(not (7 > 8))                                                          # (h)
# key idea numbers
res.append((3+5.99 < 9) and not (3+6 < 9))
# figure construction values from the build script
import re
src = open('tutorassist/template/database/pre-algebra/09-equations-and-inequalities/PA.9.4_writing-and-graphing-inequalities.txt').read()
figs = re.findall(r'\[figure\](.*?)\[/figure\]', src, re.S)
def endpoint(f):
    m = re.search(r'point O1 \(([-\d.]+), 0\)', f); return float(m.group(1)) if m else None
def is_open(f): return 'hidden' in f
def shade_dir(f):
    m = re.search(r'vector \(([-\d.]+), 0\) to \(([-\d.]+), 0\) \[navy', f)
    if m: return 'right' if float(m.group(2)) > float(m.group(1)) else 'left'
    m = re.search(r'segment \(([-\d.]+), 0\) to \(([-\d.]+), 0\) \[navy', f)
    return 'left' if float(m.group(2)) < float(m.group(1)) else 'right'
want = [(-1.5,'left',False),(3,'right',True),(2,'left',True),(-4,'right',False),(10,'left',False),
        (3,'left',False),(-2.5,'right',True),(-2,'right',True),(1,'left',False),(5,'left',False),(7,'left',True)]
got = [(endpoint(f), shade_dir(f), is_open(f)) for f in figs]
res.append(got == want)
for r in res: print(r)
