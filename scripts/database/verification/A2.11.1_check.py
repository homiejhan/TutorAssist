from statistics import mean, stdev, pstdev, variance, median
from math import isclose, sqrt

def chk(a, b, tol=0.01): return isclose(a, b, abs_tol=tol)

# Key idea: Alice / Beth (Foerster)
alice = [97,63,85,90,72]; beth = [86,79,84,78,80]
print(chk(mean(alice),81.4), chk(sum((x-81.4)**2 for x in alice),757.2), chk(variance(alice),189.3), chk(stdev(alice),13.76),
      chk(sum((x-81.4)**2 for x in beth),47.2), chk(stdev(beth),3.44))
# Example A
p = [78,92,85,70,95]; t = [82,86,84,83,85]
print(mean(p)==84, mean(t)==84, sum((x-84)**2 for x in p)==418, chk(variance(p),104.5), chk(stdev(p),10.2,0.05),
      sum((x-84)**2 for x in t)==10, chk(variance(t),2.5), chk(stdev(t),1.6,0.05))
# Example B
cars = [1]*3+[2]*5+[3]*4
print(chk(mean(cars),2.083), chk(sum((x-mean(cars))**2 for x in cars),6.917), chk(variance(cars),0.629), chk(stdev(cars),0.793,0.001), chk(pstdev(cars),0.759,0.001))
# Example C
p5 = [x+5 for x in p]; p11 = [x*1.1 for x in p]
print(mean(p5)==89, chk(stdev(p5),stdev(p)), chk(mean(p11),92.4), chk(stdev(p11),1.1*stdev(p)), chk(sum((x-92.4)**2 for x in p11),505.78), chk(stdev(p11),11.25))
# Example D
h5 = [310,290,305,295,300]; h6 = h5+[600]
print(mean(h5)==300, sum((x-300)**2 for x in h5)==250, chk(variance(h5),62.5), chk(stdev(h5),7.9,0.05),
      mean(h6)==350, sum((x-350)**2 for x in h6)==75250, chk(variance(h6),15050), chk(stdev(h6),122.7,0.05), median(h6)==302.5,
      14 < stdev(h6)/stdev(h5) < 16)

# Practice
a=[4,8,6,10,7]; print(mean(a)==7, variance(a)==5, chk(stdev(a),2.24))                                   # (a)
A=[20]*4; B=[10,30,20,20]; print(stdev(A)==0, mean(B)==20, chk(variance(B),66.67), chk(stdev(B),8.16))     # (b)
pets=[0]*5+[1]*4+[2]*2+[4]; print(mean(pets)==1, sum((x-1)**2 for x in pets)==16, chk(variance(pets),1.455), chk(stdev(pets),1.21))  # (c)
print(80-4==76, 80+4==84)                                                                               # (d)
print(chk(1.8*20+32,68), chk(1.8*3,5.4))                                                                # (f)
g=[3,4,4,5,4]; g2=g+[20]
print(mean(g)==4, chk(stdev(g),0.71), chk(mean(g2),6.67), chk(sum((x-mean(g2))**2 for x in g2),215.33), chk(variance(g2),43.07), chk(stdev(g2),6.56), stdev(g2)/stdev(g) > 9)  # (g)
s1=[1,1,9,9]; s2=[5]*4; s3=[1,5,5,9]
print(stdev(s2)==0, chk(stdev(s3),3.27), chk(stdev(s1),4.62), stdev(s2)<stdev(s3)<stdev(s1), chk(variance(s3),32/3), chk(variance(s1),64/3))  # (h)
