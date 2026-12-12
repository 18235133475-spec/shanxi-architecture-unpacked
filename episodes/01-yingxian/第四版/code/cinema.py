"""32 秒竖幅剪辑。片头和片尾用实景照片，几何运动来自 Cycles 逐帧。
启动目录可任意。先用 python3 cinema.py --test 看样本，再用 --film 成片。"""
import os,sys,time,subprocess,math,json
from datetime import datetime
from functools import lru_cache
from math import cos,sin,pi
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops,ImageOps
import numpy as np
from drone import view as realcam
from swift import swifts
from plate import cast,frame as combine,clock,rig,lift,R,ease
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
W=1080;H=1920
OUTPUT=R/'results'
MASTER=OUTPUT/'应县木塔_六道檐几层塔_第四版.mp4'
CLEAN=OUTPUT/'应县木塔_第四版_无字版.mp4'
@lru_cache(18)
def font(n,weight=700):
    x=ImageFont.truetype(str(R/'media/font/NotoSerifSC.ttf'),n)
    x.set_variation_by_axes([weight])
    return x
def window(f,a,b,i=6,o=5):
    return ease(a-i,a,f)*(1-ease(b,b+o,f))
def line(im,s,loc,n,color,weight=670,track=3,anchor='mid',shade=True):
    # 以字面中心定基线，按字宽排，留出适量标点空间。
    x,y=loc
    ff=font(n,weight);box=ff.getbbox('国')
    y=y-(box[1]+box[3])/2
    widths=[ff.getlength(g)+track for g in s]
    if anchor=='mid':x-=.5*(sum(widths)-track-(n*.45 if s[-1] in '，。、？' else 0))
    d=ImageDraw.Draw(im)
    for c,w in zip(s,widths):
        if shade:
            d.text((round(x+1),round(y+3)),c,font=ff,fill=(16,11,9,98),stroke_width=2,stroke_fill=(16,11,9,47))
        d.text((round(x),round(y)),c,font=ff,fill=color)
        x+=w
ivory=(255,248,230,255)
gold=(255,211,141,255)
ink=(48,39,31,255)
@lru_cache(20)
def title(s,s2,top,size,kind):
    im=Image.new('RGBA',(W,400))
    x=493 if s=='拆开一朵斗拱' else 526;d=ImageDraw.Draw(im)
    if kind=='opening':
        line(im,s2,(x,71),40,gold,650,12)
        d.line((198,73,291,73),fill=(234,196,133,200),width=2)
        d.line((761,73,854,73),fill=(234,196,133,200),width=2)
        line(im,s,(x,198),size,ivory,760,4)
    elif kind=='closing':
        line(im,s2,(x,68),36,(121,64,33,255),740,10,shade=False)
        line(im,s,(x,181),size,ink,740,14,shade=False)
    elif kind=='sky':
        if s2:line(im,s2,(x,78),38,(92,50,24,255),680,6,shade=False)
        line(im,s,(x,175),size,ink,730,3,shade=False)
    elif kind=='answer':
        line(im,s2,(x,76),52,ivory,740,7)
        line(im,s,(x,186),size,ivory,770,9)
    else:
        if s2:
            line(im,s2,(x,78),37,gold,640,6)
        line(im,s,(x,175),size,ivory,675,3)
    return im
@lru_cache(12)
def ramp(top,den):
    arr=np.arange(H,dtype=np.float32)/H
    if top:arr=1.-arr
    x=np.clip((arr-.605)/.38,0,1)
    r=Image.fromarray(np.uint8((x*x*(3.-2*x)*den)[:,None])).resize((W,H))
    return r
def fade(im,t):
    if t>=.9999:return im
    return im.point([min(255,round(i*t)) for i in range(256)])
def over(dst,ol,x,y,t):
    if t<.001:return
    dst.paste(ol,(x,y),mask=fade(ol.getchannel('A'),t))
def write(dst,f,content,sub,k,a,b,mid,size=63,fadein=7,fadeout=6):
    t=window(f,a,b,fadein,fadeout)
    if t<=0:return
    top=mid<750
    sh=172 if top else 156 if k=='answer' else 142
    if k=='opening':sh=174
    if k in ('sky','closing'):sh=0
    if sh and a not in (183,234):dst.paste((18,16,14),mask=fade(ramp(top,sh),t))
    if k=='opening':
        row=np.arange(H,dtype=np.float32)
        b=167*np.exp(-((row-1390)/294)**2)
        dst.paste((17,11,7),mask=fade(Image.fromarray(np.uint8(b[:,None])).resize((W,H)),t))
    lay=title(content,sub,top,size,k)
    y=mid-175+round((1-ease(a-fadein,a+5,f))*18)
    over(dst,lay,0,y,t)
def signal(dst,f):
    # 暗层定位直接用 拆分位移 + 相机矩阵 计算柱身中心的像素位置
    angle=clock(f);eye,target,lens=rig(f,lift('R5',angle))
    r=198.55;h=eye[2];theta=math.atan((target[2]-h)/r);F=lens*W/24
    for j,(z,rad) in enumerate([(15.70,11.10),(24.52,10.67),(33.11,10.22),(41.22,9.65)]):
        a=157+j*13
        t=window(f,a,249,9,8)
        if t<.001:continue
        dz=z+lift('A%d'%(j+2),angle)-h
        deep=r-rad*.42
        d=deep*cos(theta)+dz*sin(theta)
        y=round(H/2-F*(dz*cos(theta)-deep*sin(theta))/d)
        x=round(W/2-F*(rad-.5)/d)
        if y<120 or y>1640 or x<142:continue
        lay=Image.new('RGBA',(W,120))
        l=ImageDraw.Draw(lay)
        xo=round(111+(x-111)*ease(a-8,a+5,f))
        l.line((111,60,xo,60),fill=(32,22,13,198),width=5)
        l.line((111,59,xo,59),fill=(255,227,177,244),width=2)
        l.ellipse((xo-8,51,xo+8,67),fill=(255,217,153,255),outline=(86,58,29,255),width=2)
        l.ellipse((44,24,116,96),fill=(37,25,16,220),outline=(255,211,144,237),width=2)
        line(lay,'1234'[j],(80,58),45,gold,690,0,shade=False)
        over(dst,lay,0,y-60,t)
def letters(base,f):
    dst=base.copy()
    write(dst,f,'六道檐，几层塔？','山西 · 应县木塔','opening',2,40,1418,102,3,4)
    write(dst,f,'底层独占两道檐','','sky',50,94,146,63,6,5)
    write(dst,f,'拆开看，才数得清','','',112,149,1505,69)
    if 48<=f<=96:
        lay=Image.new('RGBA',(W,H))
        d=ImageDraw.Draw(lay)
        brackets=[]
        for k,(u,v) in enumerate([(444.,405.),(442.,440.)]):
            z=1+.12*(1-ease(31,96,f))
            x=round(W*.5+(u-502.76)*W/303.75*z)
            y=round(H*.5+(v-268.787)*H/540*z)
            a=round(182*ease(49+9*k,59+9*k,f))
            if not a:continue
            brackets.append((x-a,y))
            d.line((x-a,y,x,y),fill=(47,29,13,249),width=11)
            d.line((x-a,y,x,y),fill=gold,width=5)
            d.ellipse((x-10,y-10,x+10,y+10),fill=gold,outline=(72,42,16,240),width=2)
        if len(brackets)==2 and f>=68:
            (x,y),(x2,y2)=brackets
            tip=round(y+(y2-y)*ease(68,74,f))
            d.line((x,y,x,tip),fill=(47,29,13,243),width=11)
            d.line((x,y,x,tip),fill=gold,width=5)
            if tip==y2:d.line((x,tip,x2+5,tip),fill=gold,width=5)
        over(dst,lay,0,0,window(f,52,90,4,6))
    shade=window(f,183,293,7,6)
    if shade>0:dst.paste((18,16,14),mask=fade(ramp(False,142),shade))
    if 148<=f<=258:
        signal(dst,f)
    write(dst,f,'中间还藏着四层','','',183,222,1610,72)
    write(dst,f,'五明四暗，共九层','','',234,293,1606,68,8,6)
    write(dst,f,'斜撑与梁柱围成三角形','四层与五层之间  ·  暗层','',326,411,1592,63,8,7)
    write(dst,f,'抬头，再看檐下','','',438,490,1720,62)
    write(dst,f,'拆开一朵斗拱','第 五 层  ·  柱 头','sky',523,586,295,70)
    write(dst,f,'木销落进卯孔','栽 销','',610,662,278,67)
    write(dst,f,'应县木塔','拆 开 山 西','closing',709,757,183,82,13,9)
    return dst
@lru_cache(1)
def detailphoto():
    return Image.open(R/'media/psearch/hi6.jpg').convert('RGB')
def shot(f,keydir=None):
    # 实景开始。摄影素材只作平移取景和光学推拉。
    if f<45:
        p=f/45.
        pic=detailphoto()
        span=1250+165*ease(0,47,f)
        cx=2025-33*p
        cy=1420-153*(.5*p+.5*ease(0,45,f))
        return pic.resize((W,H),Image.Resampling.LANCZOS,(cx-span/2,cy-span*8/9,cx+span/2,cy+span*8/9))
    if f<97 or f>750:
        return swifts(realcam(f),f)
    keydir=keydir or R/'render'
    img=Image.open(keydir/('%04d.png'%f)).convert('RGBA')
    if f<=312 or f>=673:
        im=combine(f,img)
        t=(1.-ease(100,104,f)) if f<=312 else ease(744,748,f)
        if t>0:im=Image.blend(im,swifts(realcam(f).resize(img.size,Image.Resampling.LANCZOS),f),t)
    else:im=img.convert('RGB')
    return im if im.size==(W,H) else im.resize((W,H),Image.Resampling.LANCZOS)
def color(im,f):
    # 分镜做曝光和色彩匹配。窄光晕只作用于较亮的位置，转场由斜向掠过的晨光完成。
    if 313<=f<=420:
        from cove import expose
        im=expose(im,f)
    ext=f<=312 or f>=673
    light= (.38*math.exp(-((f-102)/3.65)**2)+.33*math.exp(-((f-746)/3.84)**2))
    if ext:gains=(1.,.986,.97);tone=1.024
    elif f<=420:gains=(1.018,1.032,1.07);tone=.984
    elif f<=504:gains=(1.02,1.005,.97);tone=.966
    else:gains=(1.013,1.0,.994);tone=.972
    curve=[]
    for g,b in zip(gains,(5,7,10)):
        for i in range(256):
            x=i/255
            u=((x**tone)*.994+.024*math.sin(pi*(2*x-1)))
            o=(239.5*u*g+b)
            curve.append(int(min(255,max(0,round(o)))))
    im=im.point(curve)
    layer=im.resize((im.width//5,im.height//5),Image.Resampling.BILINEAR).point([int(max(0,i-134)*.168) for i in range(256)]*3).filter(ImageFilter.GaussianBlur(4)).resize(im.size,Image.Resampling.BILINEAR)
    im=ImageChops.screen(im,layer)
    if light>.0003:
        xx=np.linspace(0,1,180);yy=np.linspace(0,1,320)[:,None]
        h=math.exp(-.4) if f<312 else .4
        scale=f-102 if f<312 else 746-f
        risk=np.clip(light*(.58+1.47*np.exp(-((xx+.7*yy-.81-scale*.219)/.34)**2)),0,1)
        im.paste((255,236,199),mask=Image.fromarray(np.uint8(255*risk)).resize(im.size,Image.Resampling.BICUBIC))
    return im
def tests(frames,k=None):
    dest=R/'shots'/'titles';dest.mkdir(exist_ok=True)
    for f in frames:
        img=letters(color(shot(f,k),f),f)
        img.thumbnail((540,960));img.save(dest/('%04d.jpg'%f),quality=96)
if __name__=='__main__' and '--test' in sys.argv:
    tests([int(f) for f in sys.argv[2:]])
