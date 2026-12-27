from decimal import Decimal as D
def sci(x):
    x = D(x); b = x.adjusted(); return x.scaleb(-b).normalize(), b
N = lambda a, b: D(a).scaleb(b)
res = []
res.append(sci(N('4.5',8)*N('3.2',5)) == (D('1.44'), 14))                                   # A
res.append(sci(N('8.4',-3)/N('2.1',4)) == (D('4'), -7) and sci(N('1.5',5)/N('6',2)) == (D('2.5'), 2))   # B
res.append(sci(N('6.2',5)+N('8.9',4)) == (D('7.09'), 5) and sci(N('4.3',-2)-N('7',-3)) == (D('3.6'), -2))  # C
res.append(sci(N('2.4',6)/N('8',3)) == (D('3'), 2) and N('8',3)*300 == N('2.4',6))          # D
res.append(sci(N('3',4)*N('2',5)) == (D('6'), 9))                                            # (a)
res.append(sci(N('7.5',6)*N('4',-2)) == (D('3'), 5))                                         # (b)
res.append(sci(N('9.6',8)/N('3.2',3)) == (D('3'), 5))                                        # (c)
res.append(sci(N('2',-3)/N('8',2)) == (D('2.5'), -6))                                        # (d)
res.append(sci(N('3.4',7)+N('5.1',6)) == (D('3.91'), 7))                                     # (e)
res.append(sci(N('9.2',-4)-N('6',-5)) == (D('8.6'), -4))                                     # (f)
res.append(sci(N('2',12)/N('4',6)) == (D('5'), 5))                                           # (g)
res.append(sci(N('3',8)*N('5',2)) == (D('1.5'), 11))                                         # (h)
# key idea / gold / mistakes
res.append(sci(N('6.1',15)*N('2.9',-9)) == (D('1.769'), 7) and N('1',8)+N('1',5) == D('100100000') and sci(N('1',8)+N('1',5)) == (D('1.001'), 8))
res.append(sci(N('5.9',12)*N('2.2',6)) == (D('1.298'), 19) and N('12.98',18) == N('1.298',19))
res.append(N('14.4',13) == N('1.44',14) and N('0.25',3) == N('2.5',2) and D(2000000)/D(8000) == 250)
for r in res: print(r)
