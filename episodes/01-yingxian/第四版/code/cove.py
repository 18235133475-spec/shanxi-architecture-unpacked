"""暗层内沿实际相机射线估计斜撑、枋和立柱的可见面。由侧窗入射方向建立软遮光范围。"""
from math import sin,cos,pi,sqrt,exp
from PIL import Image,ImageFilter
from numba import njit
import numpy as np
from timber import view
@njit(cache=True)
def smooth(a,b,v):
    x=min(1.,max(0.,(v-a)/(b-a)));return x*x*(3-2*x)
@njit(cache=True)
def light(res,orig,zdir,across,up,lens):
    h,w=res.shape[:2];F=w*lens/24.
    ex,ey,ez=orig
    for j in range(h):
        v=(h*.5-j-.5)/F
        for i in range(w):
            u=(i+.5-w*.5)/F
            dx=zdir[0]+across[0]*u+up[0]*v
            dy=zdir[1]+across[1]*u+up[1]*v
            dz=zdir[2]+across[2]*u+up[2]*v
            # 斜撑面与上横梁前表面
            xp=1.8245
            t=(xp-.084-ex)/max(.02,dx)
            y=-(ey+t*dy);z=ez+dz*t
            off=y-6.085
            h0=40.3085+(42.054-40.3085)/(9.6074-6.085)*off
            inb=smooth(.13,.085,abs(z-h0))*smooth(9.52,9.37,y)
            t=(xp-.128-ex)/max(.02,dx)
            ya=-(ey+t*dy);za=ez+dz*t
            ina=smooth(.125,.073,abs(za-42.251))*smooth(9.6,9.32,ya)
            # 侧向入光，横木挡光后在斜撑上留下有过渡的暗带。
            r,g,b=res[j,i,0],res[j,i,1],res[j,i,2]
            sky=smooth(113.,182.,g)*smooth(-8.,12.,b*1.-r*1.)
            q=smooth(9.15,9.42,y)
            inner=(.57+.62*exp(-((y-8.48)/.84)**2))*(1.-.33*q)
            wash=(1.083+.27*exp(-((y-8.71)/.41)**2))*(1.-.34*smooth(8.66,8.83,y-.64*(z-41.5)))
            g0=.75+.34*exp(-((y-8.32)/1.05)**2)
            low=.87-.14*smooth(41.45,40.25,z)
            strength=low+(inner*wash-low)*inb
            upper=(.66+.39*smooth(7.85,8.27,ya))*(1-.38*smooth(8.36,8.80,ya))
            strength+=ina*(upper-strength)
            # 粗估木柱曲面。天空与远处透隙保留高光滚降。
            a=dx*dx+dy*dy
            c=(ex-xp)*dx+(ey+9.654)*dy
            disc=c*c-a*((ex-xp)**2+(ey+9.654)**2-.201**2)
            post=0.
            if disc>0:
                t=(-c-sqrt(disc))/a
                if t>0.:
                    zc=ez+t*dz
                    post=smooth(0,.012,disc)*smooth(42.06,41.86,zc)*smooth(40.37,40.59,zc)*(1.-max(inb,ina))
                    strength+=post*(.65+.53*exp(-((zc-41.39)/.487)**2)-strength)
            p=smooth(.025,.24,min(float(j)/h,float(h-j)/h))
            strength=(strength*(.87+.13*p))*(1-sky)+1.08*sky
            warm=inb*smooth(8.12,8.56,y)*(1.-q)
            cool=.40*ina+.24*(1.-inb)
            lum=(r*.29+g*.58+b*.13)
            hue=.068+.16*ina+.087*post
            for k in range(3):
                val=res[j,i,k]
                c0=val*(1.-hue)+hue*lum
                colour=(1.+.049*warm-.068*cool) if k==0 else (1.+.03*warm+.022*cool) if k==1 else (1.-.075*warm+.174*cool)
                val=c0*strength*colour
                res[j,i,k]=round(max(0.,min(255.,val)))
def expose(im,f):
    e,t,lens=view((f-313)/107)
    z=np.asarray(t)-np.asarray(e);z/=np.linalg.norm(z)
    x=np.cross(z,[0.,0.,1.]);x/=np.linalg.norm(x)
    y=np.cross(x,z)
    a=np.array(im)
    light(a,np.asarray(e),z,x,y,lens)
    return Image.fromarray(a)
