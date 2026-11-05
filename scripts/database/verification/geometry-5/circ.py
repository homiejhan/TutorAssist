import math
def circ3(A,B,C):
    ax,ay=A;bx,by=B;cx,cy=C
    d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    return (ux,uy), math.dist((ux,uy),A)
def along(P,deg,t): return (P[0]+t*math.cos(math.radians(deg)), P[1]+t*math.sin(math.radians(deg)))
def tangent_pts(P,O,r):
    d=math.dist(P,O); a=math.atan2(P[1]-O[1],P[0]-O[0]); b=math.acos(r/d)
    return [(O[0]+r*math.cos(a+s*b),O[1]+r*math.sin(a+s*b)) for s in (1,-1)]
R=lambda p: tuple(round(v,4) for v in p)
