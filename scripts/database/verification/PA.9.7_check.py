from fractions import Fraction as F
res = []
def const_ratio(xs, ys):
    r = [F(y)/F(x) for x, y in zip(xs, ys)]
    return (len(set(r)) == 1), r[0]
# Example A
ok, k = const_ratio([2,5,8], [F('7'),F('17.5'),F('28')]); res.append(ok and k == F('3.5'))
# Example B
ok, _ = const_ratio([1,2,3],[5,7,9]); res.append((not ok) and all(2*x+3==y for x,y in zip([1,2,3],[5,7,9])))
# Example C: (i) y=0.5x through (6,3): k=0.5 ; (ii) y=0.25x+1.5 passes (0,1.5),(6,3)
res.append(F(3,6) == F('0.5') and 0.25*0+1.5 == 1.5 and 0.25*6+1.5 == 3)
# Example D
res.append(F(96)/F('3.2') == 30 and 30*F('7.5') == 225)
# (a)
ok, k = const_ratio([3,6,9],[12,24,36]); res.append(ok and k == 4)
# (b)
ok, _ = const_ratio([1,2,4],[3,5,9]); res.append((not ok) and all(2*x+1==y for x,y in zip([1,2,4],[3,5,9])) and [F(3),F(5,2),F(9,4)] == [F(y)/F(x) for x,y in zip([1,2,4],[3,5,9])])
# (c)
ok, k = const_ratio([4,10,14],[6,15,21]); res.append(ok and k == F('1.5'))
# (d) graph A: y=0.25x+1 through (0,1),(4,2) [not prop]; B: y=0.75x through (4,3): k=0.75
res.append(0.25*0+1 == 1 and 0.25*4+1 == 2 and 0.75*4 == 3 and F(3,4) == F('0.75'))
# (e)
res.append(F(15,6) == F('2.5') and F('2.5')*10 == 25)
# (f) y = kx test: y/x the same for every x != 0 (and y = 0 at x = 0 where defined)
def is_prop(f):
    ks = {F(f(F(xv))) / xv for xv in (1, 2, 5, -3)}
    return len(ks) == 1
fs = {'3x': lambda t: 3*t, '3x-2': lambda t: 3*t - 2, 'x/3': lambda t: t/3, '3/x': lambda t: 3/t}
res.append([k for k, f in fs.items() if is_prop(f)] == ['3x', 'x/3'] and F(1, 3) * 3 == 1 and 3*0 - 2 == -2)
# key idea: y = 4x, x/7 proportional; 4x+1, 7/x not
fk = {'4x': lambda t: 4*t, 'x/7': lambda t: t/7, '4x+1': lambda t: 4*t + 1, '7/x': lambda t: 7/t}
res.append([k for k, f in fk.items() if is_prop(f)] == ['4x', 'x/7'])
# (g)
res.append(F(52,4) == 13 and 13*7 == 91)
# (h)
res.append(F(3,2) == F('1.5') and F(12)/F('1.5') == 8)
# gold box: y=2x+3 at x=1,2
res.append(2*1+3 == 5 and 2*2+3 == 7)
for r in res: print(r)
