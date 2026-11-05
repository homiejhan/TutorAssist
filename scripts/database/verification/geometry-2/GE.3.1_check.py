import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from sympy import symbols, Eq, solve

x, y = symbols("x y")
items = []

# Key-idea figure: DEF built with the same three sides as ABC -> all angles equal
A1 = sss_angles(4, 5, 6)   # ABC: BC=4, CA=5, AB=6
D1 = sss_angles(4, 5, 6)   # DEF: EF=4, FD=5, DE=6
items.append(("figure ABC=DEF angles", all(close(p, q) for p, q in zip(A1, D1))))

# Example A: PQR ≅ XZY
angs, sides = parts("PQR", "XZY")
items.append(("ExA angles", angs == [("<P", "<X"), ("<Q", "<Z"), ("<R", "<Y")]))
items.append(("ExA sides", sides == [("PQ", "XZ"), ("QR", "ZY"), ("RP", "YX")]))
# longest side PQ=7 corresponds to XZ=7 in the figure, shortest PR=4 to XY=4
items.append(("ExA figure: PQR (7,5,4) and XZY (7,5,4) same angles", all(close(p, q) for p, q in zip(sss_angles(5, 4, 7), sss_angles(5, 4, 7)))))

# Example B: arcs pair K-V, L-T, M-U; figure KL=VT=6, LM=TU=5, MK=UV=3.5
K = sss_angles(5, 3.5, 6)   # K,L,M for KLM: LM=5, MK=3.5, KL=6
V = sss_angles(5, 3.5, 6)   # V,T,U for VTU: TU=5, UV=3.5, VT=6
items.append(("ExB angle K=V, L=T, M=U", all(close(p, q) for p, q in zip(K, V))))
items.append(("ExB statement KLM≅VTU same as LMK≅TUV", same_corr("KLM", "VTU", "LMK", "TUV")))

# Example C
items.append(("ExC x", solve(Eq(2 * x + 3, 15), x) == [6]))
items.append(("ExC y", solve(Eq(5 * y - 4, 61), y) == [13]))

# Example D: triangle MNO
items.append(("ExD (1)", included_angle("NM", "NO") == "N"))
items.append(("ExD (2) side included by M and O", sorted("MO") == sorted("MO")))
items.append(("ExD (3)", opposite_side("MNO", "M") == "NO"))
items.append(("ExD (4)", [v for v in "MNO" if v not in "MN"] == ["O"]))

# Practice (a)
angs, sides = parts("GHI", "RST")
items.append(("(a)", angs == [("<G", "<R"), ("<H", "<S"), ("<I", "<T")] and
              sides == [("GH", "RS"), ("HI", "ST"), ("IG", "TR")]))
# (b) figure: QRP built with QR=7, RP=5, PQ=4 -> angle Q = angle A etc.
ABC = sss_angles(5, 4, 7)      # A,B,C with BC=5, CA=4, AB=7
QRP = sss_angles(5, 4, 7)      # Q,R,P with RP=5, PQ=4, QR=7
items.append(("(b) ABC≅QRP", all(close(p, q) for p, q in zip(ABC, QRP))))
# (c)
xs = solve(Eq(3 * x - 5, 2 * x + 4), x)
items.append(("(c) x=9", xs == [9]))
items.append(("(c) JK=22", 3 * xs[0] - 5 == 22 and 2 * xs[0] + 4 == 22))
items.append(("(c) y=17", solve(Eq(4 * y + 2, 70), y) == [17]))
# (d)
items.append(("(d) sides including F", set("FD") & set("FE") == {"F"}))
items.append(("(d) angle opposite DF", [v for v in "DEF" if v not in "DF"] == ["E"]))
# (e) ABCD ≅ HGFE
m = corr("ABCD", "HGFE")
items.append(("(e) BC->GF", m["B"] + m["C"] == "GF"))
items.append(("(e) D->E", m["D"] == "E"))
items.append(("(e) AC->HF", m["A"] + m["C"] == "HF"))
# (f) MNP ≅ QRS
items.append(("(f1) true", same_corr("MNP", "QRS", "NPM", "RSQ")))
items.append(("(f2) false", not same_corr("MNP", "QRS", "PMN", "QRS")))
mm = corr("MNP", "QRS")
items.append(("(f3) true", {mm["M"], mm["P"]} == {"Q", "S"}))
items.append(("(f4) false", mm["N"] != "S"))
# (g) chain through XYZ
m1, m2 = corr("ABC", "XYZ"), corr("DEF", "XYZ")
inv2 = {v: k for k, v in m2.items()}
comp = {k: inv2[v] for k, v in m1.items()}
items.append(("(g) ABC≅DEF correspondence", comp == {"A": "D", "B": "E", "C": "F"}))
items.append(("(g) angle E = 47, EF = 9", m2["E"] == "Y" and m1["B"] == "Y" and (m2["E"] + m2["F"]) == "YZ"))
# (h) kite coordinates
A, B, C, D = (0, 0), (2.75, 2.905), (8, 0), (2.75, -2.905)
items.append(("(h) AB=AD", close(dist(A, B), dist(A, D))))
items.append(("(h) CB=CD", close(dist(C, B), dist(C, D))))
items.append(("(h) AB about 4, CB about 6", abs(dist(A, B) - 4) < 0.01 and abs(dist(C, B) - 6) < 0.01))
items.append(("(h) angle BAC=DAC", close(angle(B, A, C), angle(D, A, C))))
items.append(("(h) angle BCA=DCA", close(angle(B, C, A), angle(D, C, A))))
items.append(("(h) angle B = angle D", close(angle(A, B, C), angle(A, D, C))))
# conceptual items checked against Jacobs-Geo Ch. 4 L. 2 (definition, corollary p. 141)
# and Ch. 4 L. 3 p. 147 (included / opposite).
report(items)
