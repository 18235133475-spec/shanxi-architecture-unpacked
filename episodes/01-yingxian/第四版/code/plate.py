"""短片航拍合成。仅用于实际帧合成。渲染的整座木塔及所有悬空层都来自运动的三维网格。
用标定相机反投影地面与远景，固定台明和首层下檐，补远景部分为示意。"""
import os,sys
from PIL import Image,ImageDraw,ImageFilter,ImageOps
from pathlib import Path
from math import *
from functools import lru_cache
import numpy as np
from sequence import ease,rig,clock
R=Path(__file__).resolve().parents[1]
from sequence import lift
@lru_cache(1)
def source():
    return Image.open(R/'media/psearch/hi14.jpg').convert('RGB')
def shape(d,xy,c):
    d.polygon([(round(4*(x-120)),round(4*(y+380))) for x,y in xy],fill=c)
@lru_cache(2)
def aerial(mod):
    # 背景遮挡处从同次航拍右侧城镇和左侧树丛补足，前景保留原平台。
    src=source()
    big=Image.new('RGB',(3040,4080))
    big.paste(src,(-480,1520))
    top=big.crop((0,1520,3040,1690)).resize((3040,1520)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(20))
    grad=Image.linear_gradient('L').transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize(top.size).point(lambda v: int(.44*v))
    top.paste((52,110,164),mask=grad)
    big.paste(top,(0,0))
    big.paste(big.crop((0,3604,3040,3680)).resize((3040,400)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(8)),(0,3680))
    mask=Image.new('L',big.size,0)
    d=ImageDraw.Draw(mask)
    # 让不动的底层围廊屋面精确压在模型前，遮挡关系先于调色。
    edge=[(377,416),(405,410),(430,415),(457,421),(478,427),(543,427),(568,422),(586,411),(615,415),(622,410)]
    shape(d,[(120,-380),(880,-380),(880,640),(646,640),(646,412),*edge[::-1],(360,416),(360,640),(120,640)],255)
    mask=mask.filter(ImageFilter.GaussianBlur(3.))
    if mod:
        # 两侧远景分别作为遮挡补景，在塔后连接。景深随街巷到地平线的距离增加。
        left=src.crop((4*153,0,4*383,4*423)).resize((4*383,4*426),Image.Resampling.LANCZOS)
        right=src.crop((4*628,0,4*932,4*423)).resize((4*441,4*419),Image.Resampling.LANCZOS)
        city=Image.new('RGB',big.size)
        city.paste(left,(4*28,1520))
        rightmask=Image.new('L',right.size,0)
        ImageDraw.Draw(rightmask).polygon([(0,0),(1880,0),(1880,1860),(0,1860),(0,4*326),(98,4*299),(64,4*265),(98,4*239),(40,4*195)],fill=255)
        city.paste(right,(4*356,1520),rightmask.filter(ImageFilter.GaussianBlur(30)))
        city.paste(city.crop((4*29,1520,4*739,4*432+1520)).resize((3040,1728)),(0,1520))
        # 庙门屋顶和红墙按实拍轮廓压回街巷之前。
        cut=Image.new('L',big.size,0)
        d=ImageDraw.Draw(cut)
        shape(d,[(120,22),(880,22),(880,274),(748,345),(678,363),(635,361),(603,367),(581,367),(611,405),(573,410),(556,418),(439,417),(402,401),(427,370),(403,348),(368,345),(345,332),(303,321),(268,320),(193,311),(120,313)],255)
        # 避开红墙边沿，底片上围墙和树冠保持原始透视。
        shape(d,[(335,289),(386,307),(415,316),(425,325),(420,337),(396,354),(384,359),(344,345)],0)
        cut=cut.filter(ImageFilter.GaussianBlur(6.))
        city=city.filter(ImageFilter.GaussianBlur(1.15))
        # 右侧原景纵深较远，沿树梢与街道用原底片等比例取景，保留民居的高频细节。
        town=Image.new('RGB',big.size)
        town.paste(src,(-4*(120+218),1520))
        urban=Image.new('L',big.size,0)
        shape(ImageDraw.Draw(urban),[(484,252),(632,252),(626,347),(572,350),
          (555,374),(468,359),(469,329),(448,318),(449,299),(475,289),
          (485,283),(487,270),(477,264)],255)
        city.paste(town,mask=urban.filter(ImageFilter.GaussianBlur(11.5)))
        # 极远天际用线性曝光过渡。
        vmask=Image.linear_gradient('L').resize((3040,4080)).point(lambda v:round(255*ease(101,113,v)))
        from PIL import ImageChops
        # 只补本应被建筑遮挡的部分，镜头切入三维时保留两侧地平线、围墙、远山和民居。
        trace=Image.new('L',big.size,0)
        shape(ImageDraw.Draw(trace),[(495,59),(523,59),(524,115),(545,144),(589,186),
            (590,198),(577,202),(577,221),(591,236),(591,243),(580,249),(579,265),
            (595,287),(595,297),(581,303),(582,317),(604,342),(601,352),(583,358),
            (583,371),(606,390),(610,409),(564,423),(430,423),(394,404),
            (396,391),(420,372),(420,356),(403,356),(399,338),(423,319),(423,302),
            (407,297),(406,284),(427,266),(427,249),(412,242),(414,232),(432,220),
            (432,204),(419,197),(421,185),(470,144),(486,110)],255)
        trace=trace.filter(ImageFilter.GaussianBlur(6.1))
        big.paste(city,mask=ImageChops.multiply(trace,ImageChops.multiply(cut,vmask)))
    return big,mask
def transform(f,w,h):
    eye,target,lens=rig(f,lift('R5',clock(f)))
    delta=atan((target[2]-eye[2])/195.3617)+.0803363982
    F=lens*w/24.
    co=cos(delta);si=sin(delta)
    fox=1206.258
    cx=502.76166-120;cy=268.787407+380
    st=ease(236,324,f) if f<313 else 0
    cx-=24*st
    # Homography of the background, on the original nodal point
    z0=co-si*h*.5/F
    b0=co*(-h*.5/F)-si
    return tuple(4*k/z0 for k in (fox/F,cx*si/F,cx*z0-fox*w*.5/F,0,(cy*si+fox*co)/F,cy*z0+fox*b0))+(0,si/F/z0)
def cast(f,size,mod=True):
    stage,mask=aerial(mod)
    tr=transform(f,*size)
    return stage.transform(size,Image.Transform.PERSPECTIVE,tr,Image.Resampling.BICUBIC),mask.transform(size,Image.Transform.PERSPECTIVE,tr,Image.Resampling.BILINEAR)
def frame(f,img):
    from PIL import ImageChops
    p=lift('R5',clock(f))/49.68
    base,mask=cast(f,img.size)
    from swift import swifts
    swifts(base,f)
    # 主体反差、侧阳打在瓦面上的亮度和天空反射
    alpha=ImageChops.multiply(img.getchannel('A'),mask)
    lut=[min(255,max(0,round(255*(max(0,(a-12)/226)**.995)*gain+12))) for gain in (1.075,1.047,.979) for a in range(256)]
    subject=img.convert('RGB').point(lut)
    # 阳光照亮的朱漆在 AgX 下过饱和，针对红色通道分离瓦石与木构，避免改变远景和屋檐。
    red,green,blue=subject.split()
    chroma=ImageChops.subtract(red,green).point([int(255*ease(28,85,i)) for i in range(256)])
    burnt=[min(255,round(a*k+2)) for k in (.846,.904,.953) for a in range(256)]
    subject.paste(subject.point(burnt),mask=chroma)
    # 铁刹的镜面高光应弱于灰瓦。根据世界标高解算遮罩位置。
    eye,target,lens=rig(f,lift('R5',clock(f)))
    fy=lens*img.width/24
    the=atan((target[2]-eye[2])/198.55)
    top=img.height*.5-fy*tan(atan((56.25+lift('R5',clock(f))-eye[2])/198.55)-the)
    if top>0:
        band=Image.new("L",img.size,0)
        ImageDraw.Draw(band).rectangle((0,0,img.width,round(top)),fill=255)
        band=band.filter(ImageFilter.GaussianBlur(.006*img.width))
        subject.paste(subject.point([round(a*k) for k in (.70,.70,.74) for a in range(256)]),mask=band)
    from projection import project
    subject=project(f,subject,alpha,source)
    base.paste(subject,mask=alpha)
    return base
if __name__=='__main__':
    P=R/'shots'/'wide';P.mkdir(exist_ok=True)
    for f in [1,97,160,217,290,312]:
        im=Image.open(R/'shots/a'/('%04d.png'%max(f,97)))
        (cast(97,im.size,False)[0] if f==1 else frame(f,im)).save(P/('%04d.jpg'%f),quality=97)
