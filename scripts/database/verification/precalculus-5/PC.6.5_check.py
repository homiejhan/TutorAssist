# Verification for PC.6.5 — sympy/numpy recomputation from the statements.
from math import *
import sympy as sp
import numpy as np
R=radians; D=degrees
def chk(n,c): print(n, bool(c))
def dirangle(a,b):  # independent: atan2, no quadrant reasoning
    return D(atan2(b,a))%360
# Example A
v=sp.Matrix([4,-5])-sp.Matrix([-2,3]); chk("A comp", list(v)==[6,-8])
chk("A mag", sp.sqrt(v.dot(v))==10)
uv=v/10; chk("A unit", list(uv)==[sp.Rational(3,5),-sp.Rational(4,5)] and sp.simplify(uv.dot(uv))==1)
# Example B
u=sp.Matrix([3,-1]); w=sp.Matrix([-2,5])
chk("B sum", list(u+w)==[1,4])
t=3*u-2*w; chk("B 3u-2v", list(t)==[13,-13] and sp.sqrt(t.dot(t))==13*sp.sqrt(2) and round(13*sqrt(2),2)==18.38)
# Example C
chk("C", round(sqrt(58),2)==7.62 and round(dirangle(-3,-7),1)==246.8 and round(D(atan(7/3)),1)==66.8)
chk("C check", round(sqrt(58)*cos(R(246.8)),2)==-3.0 and round(sqrt(58)*sin(R(246.8)),2)==-7.0)
# Example D: bearing S35W -> east/north components directly from bearing (clockwise from north)
brg=180+35; e=240*sin(R(brg)); n=240*cos(R(brg))
chk("D", round(e,2)==-137.66 and round(n,2)==-196.60 and round(dirangle(e,n),6)==235)
# Practice
a=sp.Matrix([-3,4])-sp.Matrix([5,-2]); chk("a", list(a)==[-8,6] and sp.sqrt(a.dot(a))==10)
v=sp.Matrix([7,-24]); m=sp.sqrt(v.dot(v)); uu=v/m; chk("b", m==25 and list(uu)==[sp.Rational(7,25),-sp.Rational(24,25)] and uu.dot(uu)==1)
u=sp.Matrix([4,-3]); v=sp.Matrix([-1,6])
chk("c", list(u-v)==[5,-9] and list(-2*u+5*v)==[-13,36] and sp.sqrt((u+v).dot(u+v))==3*sp.sqrt(2) and round(3*sqrt(2),2)==4.24)
chk("d", round(dirangle(5,5*sqrt(3)),6)==60 and round(dirangle(-2,-2),6)==225 and round(dirangle(4,-9),1)==294.0 and round(D(atan(-9/4)),1)==-66.0)
th=sp.rad(210); chk("e", sp.simplify(12*sp.cos(th)+6*sp.sqrt(3))==0 and sp.simplify(12*sp.sin(th)+6)==0)
w=sp.Matrix([-5,12]); f=15*w/sp.sqrt(w.dot(w))
chk("f", list(f)==[sp.Rational(-75,13),sp.Rational(180,13)] and sp.sqrt(f.dot(f))==15 and round(-75/13,2)==-5.77 and round(180/13,2)==13.85)
chk("g", round(18*cos(R(52)),2)==11.08 and round(18*sin(R(52)),2)==14.18)
brg=360-40; e=30*sin(R(brg)); n=30*cos(R(brg))
chk("h", round(e,2)==-19.28 and round(n,2)==22.98 and round(dirangle(e,n),6)==130 and round(n/4,2)==5.75 and round(-e/4,2)==4.82)
