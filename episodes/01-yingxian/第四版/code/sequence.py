from math import *
def ease(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def clock(f):
    if f<=312:return 121+69*max(0,min(1,(f-97)/135))
    if f<=504:return 201.
    if f<=600:return 241+(f-505)*35/95
    if f<=672:return 277+(f-601)*39/71
    return 312+42*min(1,(f-673)/79)
def rig(f,h):
    # real plate 960x540, principal point 502.76,268.79
    p=h/49.68
    later=f>=673
    push=ease(236,324,f) if not later else 0
    dx=0 if later else 4.6*push
    lens=95.30931/(1+.594*p)*(1+.81*push)
    radius=195.3617
    a=radians(86.68757+dx)
    zc=50.86365
    target=35.13514+24.56*p+push*5.55
    return ((sin(a)*radius,-cos(a)*radius,zc),(0,0,target),lens)

def lift(name,v):
    """按五明四暗拆为九组，每个明层保留自己的屋面，8个间隙独立错时打开。"""
    if name in ('F0','R0','F1','R1'):return 0.
    stop=(int(name[1])-1)*2-(1 if name[0]=='A' else 0)
    if 191<=v<=240:return 0.
    return sum((4.15 if j%2 else 3.82)*ease(121+(8-j)*1.78,173+(8-j)*1.78,v)*(1-ease(312+j*.63,347+j*.63,v)) for j in range(1,stop+1))
