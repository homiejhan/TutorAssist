import math
res = []
# Example A(i): SAS 5,5,106 -> third side and classification; (ii) 3-4-5 right
c = math.sqrt(5*5+5*5-2*5*5*math.cos(math.radians(106)))
res.append(abs(c-7.99) < 0.02 and 106 > 90)                           # isosceles obtuse
res.append(3*3+4*4 == 5*5)                                            # right scalene
res.append(180-47-85 == 48 and max(47,85,48) < 90)                    # B acute scalene
x = 180/6; res.append(x == 30 and (x, 2*x, 3*x) == (30, 60, 90))      # C
res.append(42+65 == 107 and 180-107 == 73 and 42+65+73 == 180)        # D
# figure D: ray direction from B to C is 180-65 = 115 deg (triangle built with AB on +x axis)
res.append(180-65 == 115 and 180-70 == 110)
res.append(180/3 == 60)                                               # (a)
res.append(90+35+55 == 180)                                           # (b)
res.append(180-112-29 == 39 and 112 > 90)                             # (c)
res.append(90-58 == 32)                                               # (d)
x = 180/6; res.append((x, x, 4*x) == (30, 30, 120) and 120 > 90)      # (e)
res.append(55+70 == 125 and 180-125 == 55 and 55+70+55 == 180)        # (f)
res.append(130-48 == 82 and 180-130 == 50 and 48+82+50 == 180)        # (g)
res.append(91+91 > 180 and 90+90 == 180)                              # (h) conceptual: checked against Jacobs-Geo Theorem 20
for r in res: print(r)
