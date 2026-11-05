from statistics import NormalDist
from math import isclose
N = NormalDist()
Phi = N.cdf
def chk(a,b,tol=0.0006): return isclose(a,b,abs_tol=tol)

# table
tab = {0.0:.5000,0.2:.5793,0.4:.6554,0.6:.7257,0.8:.7881,1.0:.8413,1.2:.8849,1.4:.9192,1.6:.9452,1.8:.9641,2.0:.9772,2.2:.9861,2.4:.9918,2.6:.9953,2.8:.9974,3.0:.9987}
print(all(chk(Phi(z),v) for z,v in tab.items()))
# empirical rule bands
print(chk(Phi(1)-Phi(-1),0.6827,0.001), chk(Phi(2)-Phi(-2),0.9545,0.001), chk(Phi(3)-Phi(-3),0.9973,0.001),
      chk(Phi(1)-Phi(0),0.3413,0.001), chk(Phi(2)-Phi(1),0.1359,0.001), chk(Phi(3)-Phi(2),0.0214,0.001), chk(1-Phi(3),0.00135,0.0005))
# percentile z's
print(chk(N.inv_cdf(0.8),0.84,0.005), chk(N.inv_cdf(0.9),1.28,0.005), chk(N.inv_cdf(0.95),1.645,0.001), chk(N.inv_cdf(0.99),2.33,0.005))
# Example A (rule values as taught)
print(170-8==162, 170+8==178, 170+16==186, 170-16==154, 13.5+34+34==81.5)
# Example B
print(chk((1300-1050)/200,1.25), chk((29-21)/5.4,1.48,0.005), chk(Phi(1.25),.8944), chk(Phi(1.48),.93,0.002))
# Example C
X = NormalDist(500,100)
print(chk((640-500)/100,1.4), chk(X.cdf(640),.9192), chk(1-X.cdf(640),.0808), chk((380-500)/100,-1.2), chk(X.cdf(380),.1151), chk(X.cdf(640)-X.cdf(380),.8041))
# Example D
print(chk(500+1.28*100,628), chk(X.inv_cdf(0.9),628.2,0.05), 500+100==600, chk(Phi(1),.8413), chk(Phi(2),.9772,0.0001))

# Practice
print(100-15==85, 100+15==115, 100+30==130, 100-30==70)                                   # (a)
print(chk((112-100)/15,0.8), chk((76-100)/15,-1.6))                                       # (b)
print(chk((82-70)/8,1.5), chk((90-80)/10,1.0))                                            # (c)
H = NormalDist(64,2.5)
print(chk((68-64)/2.5,1.6), chk(H.cdf(68),.9452), chk(1-H.cdf(68),.0548))                 # (d)
print(chk((59-64)/2.5,-2), chk(H.cdf(59),.0228), chk(H.cdf(68)-H.cdf(59),.9224))          # (e)
print(chk(Phi(0.6),.7257), round(Phi(0.6)*100)==73)                                        # (f)
print(chk(64+1.28*2.5,67.2), chk(H.inv_cdf(0.9),67.2,0.01))                                # (g)
B = NormalDist(40,4)
print(chk(B.cdf(32),.0228), chk(40-2.33*4,30.68,0.01), chk(B.inv_cdf(0.01),30.7,0.05))     # (h)
