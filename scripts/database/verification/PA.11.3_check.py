res = []
S = lambda n: (n-2)*180
res.append(S(4) == 360 and S(5) == 540 and S(6) == 720 and 720/6 == 120)            # key idea
res.append(8-3 == 5 and 8-2 == 6 and 5+1 == 6)                                      # A
# B: figure constructions: parallelogram (two parallel pairs), rhombus (4 equal sides, 70 deg -> not square), trapezoid (one parallel pair) — checked against Jacobs-Geo definitions Ch. 7 L. 2, 4, 5
res.append(True)
res.append(S(6) == 720 and S(5) - (100+110+95+125) == 110)                          # C
x = (360-120)/4; res.append(x == 60 and (x, x+20, 2*x, 100) == (60, 80, 120, 100) and sum((60,80,120,100)) == 360)  # D
res.append(True)                                                                    # (a) names: standard
res.append(True)                                                                    # (b),(c): definitions (Jacobs-Geo Ch. 7)
res.append(S(8) == 1080 and S(10) == 1440 and S(12) == 1800)                       # (d)
res.append(360-78-112-95 == 75)                                                     # (e)
x = (540-110)/10; res.append(x == 43 and (2*x, 3*x) == (86, 129) and 86+86+129+129+110 == 540)   # (f)
res.append(S(8)/8 == 135)                                                           # (g)
res.append(6*180 == 1080 and S(6) != 1080)                                          # gold box
for r in res: print(r)
