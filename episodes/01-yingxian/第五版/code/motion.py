"""Fractional sampling for the interior shots.
At each sampling point between two consecutive native frames, estimate a symmetric
displacement on a sparse grid. Full resolution sampling is only applied once.
"""
import numpy as np
from numba import njit
from PIL import Image
from functools import lru_cache

@njit(cache=True,fastmath=True)
def block(a,b,step,m):
    h,w=a.shape
    vel=np.zeros((h//step+2,w//step+2,2),np.float32)
    for j in range(vel.shape[0]):
        for i in range(vel.shape[1]):
            x=min(w-18,max(18,i*step)); y=min(h-18,max(18,j*step))
            px,py=0,0
            for k in (4,2,1):
                score=1e12
                r=3 if k==4 else 1
                for v in range(py-k*r,py+k*r+1,k):
                    if abs(v)>m:continue
                    ya=y-(v//2)
                    for u in range(px-k*r,px+k*r+1,k):
                        if abs(u)>m:continue
                        xa=x-(u//2)
                        cost=.8*(u*u+v*v)
                        for jj in range(ya-7,ya+8,2):
                            for ii in range(xa-7,xa+8,2):
                                cost+=abs(a[jj,ii]-b[jj+v,ii+u])
                        if cost<score:score=cost;qx=u;qy=v
                px=qx;py=qy
            vel[j,i,0]=2*px;vel[j,i,1]=2*py
    return vel

@njit(cache=True,fastmath=True)
def sample(a,b,t,d,s):
    h,w,cc=a.shape
    r=np.empty_like(a)
    for j in range(h):
        y=j//s;fy=j/s-y
        for i in range(w):
            x=i//s;fx=i/s-x
            vx=(1-fy)*((1-fx)*d[y,x,0]+fx*d[y,x+1,0])+fy*((1-fx)*d[y+1,x,0]+fx*d[y+1,x+1,0])
            vy=(1-fy)*((1-fx)*d[y,x,1]+fx*d[y,x+1,1])+fy*((1-fx)*d[y+1,x,1]+fx*d[y+1,x+1,1])
            ax=min(max(i-t*vx,0.),w-1.00001);ay=min(max(j-t*vy,0.),h-1.00001)
            bx=min(max(i+(1-t)*vx,0.),w-1.00001);by=min(max(j+(1-t)*vy,0.),h-1.00001)
            p=int(ax);q=int(ay);u=int(bx);v=int(by)
            ax-=p;ay-=q;bx-=u;by-=v
            for c in range(3):
                z=(1-ay)*((1-ax)*a[q,p,c]+ax*a[q,p+1,c])+ay*((1-ax)*a[q+1,p,c]+ax*a[q+1,p+1,c])
                l=(1-by)*((1-bx)*b[v,u,c]+bx*b[v,u+1,c])+by*((1-bx)*b[v+1,u,c]+bx*b[v+1,u+1,c])
                r[j,i,c]=int(.5+(1-t)*z+t*l)
    return r

def tween(a,b,t,m):
    if t<.001:return a
    if t>.999:return b
    def mono(im):return np.asarray(im.convert('L').resize((540,960),Image.Resampling.BOX),np.float32)
    step=10
    d=block(mono(a),mono(b),step,m)
    return Image.fromarray(sample(np.asarray(a),np.asarray(b),t,d,step*2))
