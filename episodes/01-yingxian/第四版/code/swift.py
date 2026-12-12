"""三维小型飞鸟。按相机世界位置投影，翼肘、腕、羽尖分时拍动。
飞行在塔后，随焦距与机位变动。只用在视频，不生成平面素材。"""
from math import *
from sequence import ease,lift,rig,clock
from drone import zoom
from PIL import Image,ImageDraw,ImageFilter,ImageChops
def swifts(im,f):
    if not (45<=f<=190 or f>=673):return im
    w,h=im.size
    eye,tar,lens=rig(f,lift('R5',clock(f)))
    az=atan2(eye[0],-eye[1])
    pitch=atan2(tar[2]-eye[2],195.3617)
    fx=lens*w/24.
    sn,cs=sin(pitch),cos(pitch)
    comeback=f>=673
    # 整组由远而近，三段滑行相互错开
    flock=[(0,0.,0,0,0),(.22,1.16,1.28,2,1),(.48,-1.33,2.2,3,2),(.57,.62,-.57,-.4,3),(.93,-2.62,5.76,12,4)]
    if comeback:flock=[(0,.68,0,2,4),(.38,-1.,2,3,1),(.49,1.03,1,7,0)]
    for lag,rise,extra,far,j in flock:
        layer=None
        for n in range(4):
            t=(f+(n-1.5)*.115-(674 if comeback else 39))/24.-lag
            di=-1. if comeback else 1.
            X=(-38.+(16.8+.26*j)*t+extra+1.116*sin(t*1.33+j))*di
            Y=41.+far+10.*t-4.1*sin(t*1.42+1.32*j)
            Z=(66.5 if comeback else 47.1)+rise+(2.32 if not comeback else -2.8)*t+1.38*sin(t*1.66+2.2*j)
            deep=Y+195.3617-195.3617*zoom(f)/(1.+zoom(f))
            z=Z-50.86365
            def project(x,y,u):
                k=fx/((deep+y)*cs+(z+u)*sn)
                return (w*.5+(X+x)*k,h*.5-((z+u)*cs-(deep+y)*sn)*k)
            cx,cy=project(0.,0.,0.)
            if not -12<cx<w+12 or not -12<cy<h+12:continue
            if layer is None:
                bx=int(cx)-20;by=int(cy)-18
                layer=Image.new('L',(40*5,36*5))
            beat=(5.26+.39*j)*t*2*pi+1.55*j
            glide=.21+.79*ease(-.38,.3,cos(4.366*t+2*j))
            bank=.44*sin(t*2.2+j)+.21
            heading=.55+.31*cos(t*1.22+1.3*j)
            def point(u,v,b=0.):
                a=di*(u*cos(heading)-v*sin(heading))
                l=u*sin(heading)+v*cos(heading)
                z0=v*sin(bank)+b
                xp,yp=project(a,l,z0)
                return round(5*(xp-bx)),round(5*(yp-by))
            def shape(path):
                ImageDraw.Draw(layer).polygon(path,fill=118)
            shape([point(a,b) for a,b in [(.09,0),(.044,.028),(-.047,.018),(-.107,.026),(-.072,0),(-.107,-.026),(-.047,-.019),(.044,-.027)]])
            for side in (-1,1):
                e=.052*sin(beat)*glide
                wrist=.085*sin(beat-.38)*glide
                end=.133*sin(beat-.93)*glide
                shape([point(a,side*b,c) for a,b,c in [(.031,.0,0),(.048,.069,e),(.039,.127,wrist),(-.062,.207,end),(-.017,.125,wrist),(-.022,.06,e),(-.044,.005,0)]])
        if layer is not None:
            m=layer.resize((40,36),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.32*w/1080))
            if f<108 or f>739:
                sky=im.crop((bx,by,bx+40,by+36)).getchannel('B').point(lambda t: round(255*ease(123,164,t)))
                m=ImageChops.multiply(m,sky)
            im.paste((34,37,45),(bx,by,bx+40,by+36),mask=m)
    return im
