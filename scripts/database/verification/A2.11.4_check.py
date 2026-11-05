from math import sqrt, isclose
import random, statistics as st, collections
def chk(a,b,tol=0.001): return isclose(a,b,abs_tol=tol)

# Key idea: max of sqrt(p(1-p)) is 0.5
print(max(sqrt(p*(1-p)) for p in [i/1000 for i in range(1001)]) == 0.5, chk(1/sqrt(1000), 0.0316, 0.001))
# Example A
print(chk(220/400, 0.55), chk(1/sqrt(400), 0.05), chk(2*sqrt(0.55*0.45/400), 0.0497, 0.0002))
# Example B
print(1/sqrt(2500) == 0.02, chk(1/sqrt(1600), 0.025))
# Example C
print(chk(2*4/sqrt(64), 1), chk((41.2-40)/(4/sqrt(64)), 2.4))
# Example D: reproduce the simulation (seed 7)
random.seed(7)
treat=[22,25,20,26,24,21,27,23,19,23]; ctrl=[19,21,18,22,20,17,23,24,19,22]
print(st.mean(treat)==23.0, st.mean(ctrl)==20.5)
allv=treat+ctrl; obs=2.5; diffs=[]
for _ in range(1000):
    random.shuffle(allv); diffs.append(st.mean(allv[:10])-st.mean(allv[10:]))
bins=collections.Counter(round(d*2)/2 for d in diffs)
table={-3.5:4,-3:7,-2.5:23,-2:36,-1.5:83,-1:95,-0.5:179,0:126,0.5:191,1:90,1.5:90,2:35,2.5:28,3:9,3.5:3,4:1}
print(all(bins.get(k,0)==v for k,v in table.items()), sum(table.values())==1000,
      sum(1 for d in diffs if d>=obs-1e-9)==27, 28+9+3+1==41, chk(st.mean(diffs),0,0.1))

# Practice
print(chk(540/900,0.60), chk(1/sqrt(900),0.0333,0.0005), chk(0.6-1/30,0.567,0.001), chk(0.6+1/30,0.633,0.001))   # (a)
print(1/sqrt(625)==0.04, 1/sqrt(100)==0.1)                                                                      # (b)
print(chk(1/sqrt(3600),0.0167,0.0005), chk(0.51-1/60,0.493,0.0005), chk(0.51+1/60,0.527,0.0005), 0.51-1/60<0.50<0.51+1/60)   # (c)
print(chk(2*1.5/sqrt(100),0.3), chk(6.3-0.3,6.0), chk(6.3+0.3,6.6), 7>6.6)                                       # (d)
print(chk(6/sqrt(2),4.24,0.01))                                                                                  # (e)
print(chk(1/sqrt(225),0.0667,0.0005), chk(0.58-1/15,0.513,0.0005), chk(0.58+1/15,0.647,0.0005), 1/sqrt(10000)==0.01, chk(0.52-0.01,0.51), chk(0.52+0.01,0.53), 0.58-1/15 < 0.52+0.01)   # (f) overlap 51.3-53
print(180/1000==0.18, 0.18>0.05)                                                                                 # (g)
print(12/1000==0.012, 0.012<0.05)                                                                                # (h)
