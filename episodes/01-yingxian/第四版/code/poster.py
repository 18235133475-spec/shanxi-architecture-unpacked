"""竖幅视频的 3:4 海报帧。沿用三维主体、同一帧相机与合成底片，扩大取景范围重新排片名。"""
from cinema import *
from plate import transform,aerial
import sys
def poster(f,kd):
    raw=Image.open(kd/('%04d.png'%f)).convert('RGBA')
    im=combine(f,raw)
    im=im.resize((1080,1920),Image.Resampling.LANCZOS)
    a,b,c,d,e,j,g,h=transform(f,1080,1920)
    shift=350
    ext=aerial(True)[0].transform((1440,1920),Image.Transform.PERSPECTIVE,
         (a,b,c-shift*a,d,e,j,g,h),Image.Resampling.BICUBIC)
    ext.paste(im,(shift,0))
    # 柔和边角压暗，保留自然天光和梁架本身的反差。
    ext=color(ext,f)
    yy,xx=np.ogrid[-1:1:1920j,-1:1:1440j]
    vign=Image.fromarray(np.uint8(255*.071*(xx**2+yy**2)))
    ext.paste((47,28,12),mask=vign)
    ext=ext.convert('RGBA')
    d=ImageDraw.Draw(ext)
    cinn=(149,49,30,255);k=(44,37,29,255)
    def ver(word,x,y,sz,sp,col,w):
        for i,u in enumerate(word):
            d.text((x,y+sp*i),u,fill=col,font=font(sz,w),anchor='mm')
    d.rounded_rectangle((288,133,392,239),radius=5,fill=cinn)
    d.rounded_rectangle((293,138,387,234),radius=4,outline=(255,239,201,196),width=2)
    ver('拆开',362,160,40,43,ivory,730);ver('山西',318,160,40,43,ivory,730)
    ver('应县木塔',337,350,163,176,k,830)
    ver('到底有几层',157,347,78,92,(94,48,28,255),700)
    d.text((169,809),'？',font=font(76,730),fill=cinn,anchor='mm')
    d.line((227,297,227,888),fill=(125,90,62,192),width=2)
    return ext.convert('RGB')
if __name__=='__main__':
    d=R/'render' if len(sys.argv)==1 else R/'shots'/sys.argv[1]
    im=poster(int(sys.argv[2]) if len(sys.argv)>2 else 221,d)
    dest=R/'results'/'应县木塔_竖版封面.jpg' if len(sys.argv)==1 else R/'work'/'stage-poster.jpg'
    im.save(dest,quality=96,subsampling=0,comment=b'Photo: Charlie fong, CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Pagoda_of_Fogong_Temple_at_Dust.jpg | CG, compositing and typography CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/')
    im.resize((432,576),Image.Resampling.LANCZOS).save(R/'work'/'cover-look.jpg',quality=94)
