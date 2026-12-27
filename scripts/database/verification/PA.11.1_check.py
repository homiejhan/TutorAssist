import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from figcheck import check
res = []
# classification per Jacobs-Geo Ch. 3 L. 3 definitions
def cls(m): return 'right' if m == 90 else 'straight' if m == 180 else 'acute' if m < 90 else 'obtuse'
res.append(cls(115) == 'obtuse')                                      # A
res.append(90-37 == 53 and cls(53) == 'acute')                        # B
res.append(180-48 == 132 and cls(132) == 'obtuse')                    # C
res.append(180-71 == 109 and 71+109+71+109 == 360)                    # D
res.append([cls(m) for m in (90,17,180,134)] == ['right','acute','straight','obtuse'])  # (a)
res.append(cls(62) == 'acute')                                         # (b)
res.append(90-23 == 67 and 180-23 == 157)                              # (c)
x = 90/5; res.append(x == 18 and 4*x == 72 and x+4*x == 90)            # (d)
res.append(180-125 == 55)                                              # (e)
res.append(180-38 == 142 and 38+142+38+142 == 360)                     # (f)
res.append(90-54 == 36)                                                # (g)
res.append(180-100 == 80 and cls(100)=='obtuse' and cls(80)=='acute')  # (h)
res.append(90-32 == 58 and 180-32 == 148)                              # key idea
# figure labels recomputed from constructions
res.append(all(ok for _, ok in check('tutorassist/template/database/pre-algebra/11-angles-triangles-and-polygons/PA.11.1_angles-and-angle-relationships.txt')))
for r in res: print(r)
