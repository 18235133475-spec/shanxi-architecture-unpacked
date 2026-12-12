"""航拍机位。把摄影片中塔与前院、街巷分在两层，以标定焦距绕塔心后退。
远景遭塔遮挡的部分在 plate.py 中由两侧延展。摄影口径为素材再构图。"""
from math import *
from functools import lru_cache
from PIL import Image,ImageFilter,ImageDraw
from plate import cast
from sequence import ease,lift,rig,clock
@lru_cache(1)
def cards():
    w,h=1080,1920
    base=cast(97,(w,h),False)[0]
    back=cast(97,(w,h),True)[0]
    # 东侧斜视的几层八角轮廓
    path=[(310,5),(690,5),(662,174),(574,189),(584,190),(583,194),(568,199),
          (570,211),(576,213),(576,218),(568,222),(569,226),(587,236),(588,240),(574,244),(574,254),(576,257),
          (575,267),(571,270),(574,274),(593,286),(591,293),(576,299),(576,307),(581,311),(581,318),
          (573,325),(591,338),(599,345),(598,349),(576,355),(578,375),(572,380),(603,399),(609,405),
          (656,408),(676,389),(714,399),(819,435),(813,588),(144,590),(186,391),(238,362),
          (312,340),(341,335),(372,357),(388,366),(404,358),(412,355),(409,347),(401,342),(422,325),
          (432,319),(425,316),(425,306),(431,301),(429,297),(415,296),(413,290),(433,276),(435,270),(431,266),
          (431,260),(434,257),(433,246),(429,245),(424,241),(426,237),(440,226),(442,222),(437,220),
          (436,210),(441,208),(443,198),(429,197),(426,192),(434,187),(372,168)]
    def xy(u,v):return (round(w/2+(u-502.76)*w/303.75),round(h/2+(v-268.79)*h/540))
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).polygon([xy(u,v) for u,v in path],fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(3.1))
    return base,back,mask
def zoom(f):
    return .117*(1-ease(31,96,f)) if f<97 else .086*ease(750,775,f) if f>750 else 0.
def view(f):
    # 195 m 主景，近处地面持同一投影，远处街巷的视差小于塔体。
    fg,bg,m=cards()
    t=zoom(f)
    w,h=fg.size
    def retake(im,sc,dx=0.,dy=0.):
        u=(w-w/sc)*.5;v=(h-h/sc)*.5
        return im.resize((w,h),Image.Resampling.LANCZOS,(u+dx,v+dy,w-u+dx,h-v+dy))
    base=retake(bg,1.+.41*t,127*t,-49*t)
    over=retake(fg,1.+t)
    base.paste(over,mask=retake(m,1.+t))
    return base
