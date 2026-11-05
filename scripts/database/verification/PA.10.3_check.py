from decimal import Decimal as D
def sci(x):
    """return (a, b) with 1<=a<10 for Decimal x>0"""
    x = D(x); b = x.adjusted(); a = x.scaleb(-b); return a.normalize(), b
res = []
res.append(sci('390000000000') == (D('3.9'), 11))
res.append(sci('52700000') == (D('5.27'), 7))                                  # A
res.append(sci('0.000608') == (D('6.08'), -4))                                 # B
res.append(D('3.05').scaleb(5) == D('305000') and D('9.2').scaleb(-3) == D('0.0092'))   # C
res.append(D('9.8').scaleb(5) < D('4.1').scaleb(6) and D('32').scaleb(4) == D('3.2').scaleb(5) and D('32').scaleb(4) < D('4').scaleb(5))  # D
res.append(D('9.8').scaleb(5) == D('980000') and D('4.1').scaleb(6) == D('4100000'))
res.append(sci('8400000') == (D('8.4'), 6))                                    # (a)
res.append(sci('0.00000351') == (D('3.51'), -6))                               # (b)
res.append(sci('93000000000') == (D('9.3'), 10) and D('93').scaleb(9) == D('93000000000'))  # (c)
res.append(D('6.07').scaleb(4) == D('60700') and D('1.5').scaleb(-2) == D('0.015'))          # (d)
res.append(D('62').scaleb(5) == D('6.2').scaleb(6) and D('62') == D('6.2') * 10 and D('0.9').scaleb(-2) == D('9').scaleb(-3) == D('0.009'))  # (e)
res.append(D('45').scaleb(3) == D('4.5').scaleb(4))  # mistakes: 45 x 10^3 = 4.5 x 10^4
res.append(D('7.3').scaleb(8) < D('2.1').scaleb(9) and D('7.3').scaleb(8) == D('730000000'))  # (f)
vals = [D('5.6').scaleb(-4), D('8.2').scaleb(-5), D('1.1').scaleb(-3)]
res.append(sorted(vals) == [vals[1], vals[0], vals[2]] and vals == [D('0.00056'), D('0.000082'), D('0.0011')])  # (g)
res.append(sci('0.0000075') == (D('7.5'), -6) and D('1').scaleb(-4) > D('0.0000075'))        # (h)
res.append(D('6.08').scaleb(4) == D('60800') and D('0.45').scaleb(5) == D('45000') == D('45').scaleb(3))  # mistakes
for r in res: print(r)
