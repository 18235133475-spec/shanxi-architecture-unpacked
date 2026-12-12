"""Director's annotated V5 cut. No Blender installation required to add the graphics to the clean master."""
from sequence5 import *
from anchors import xy
import numpy as np
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageOps,ImageChops
iv=(255,249,231,255);gold=(255,214,141,255);ink=(44,32,21,255)
size=(1080,1920)
# (time in, time out, sentence, upper line, layout, type size)
cues=[
 (0,2.5,'六道檐，几层塔？','山西  ·  应县木塔','open',101),
 (2.63,5.95,'从塔尖往下，数一数','','sky',65),
 (6.04,9.43,'最下面两道檐，同属第一层','','top',61),
 (9.59,12.98,'从下往上数，五层门窗','','sky',62),
 (13.62,17.46,'两层之间，怎么还有一层？','塔身拆解  ·  结构示意','sky',56),
 (17.60,20.86,'明层之间，藏着四个暗层','','sky',59),
 (20.96,23.50,'五明四暗，共九层','','sky',69),
 (23.51,26.44,'走进最上面的暗层','第四、第五明层之间','bottom',70),
 (26.72,30.72,'斜撑、立柱和横木','暗层内部','top',69),
 (30.81,34.42,'围成三角，撑稳塔身','','top',68),
 (34.64,37.94,'再往上，谁托着屋檐？','第五明层','bottom',68),
 (38.16,41.89,'柱头上，有一朵斗拱','第五明层  ·  构造示意','top',67),
 (41.99,45.12,'栌斗上，先放一层短栱','','blue',64),
 (45.24,48.48,'这根华栱，向檐外伸出','','blue',62),
 (48.62,50.50,'上下两块，怎么对准？','','top',65),
 (50.59,52.76,'看这枚小木销','','top',71),
 (52.87,56.37,'下端先落进方孔','','top',69),
 (56.46,59.48,'上面的木头对准销头落下','','top',65),
 (59.56,61.99,'斗拱合上，木销藏住了','','top',60),
 (62.16,66.41,'木塔合上，四个暗层也藏住了','','sky',55),
 (66.69,69.95,'五明四暗，共九层','应县木塔  ·  六道檐','close',85)
]
def srt():
    def ts(t):
        ms=round(round(24*t)*1000/24);s,m=divmod(ms,1000)
        return f'00:{s//60:02}:{s%60:02},{m:03}'
    SRT.write_text('\n\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n'+(sub+'\n' if sub else '')+s for i,(a,b,s,sub,_,_) in enumerate(cues))+'\n',encoding='utf-8-sig')
@lru_cache(36)
def face(n,w):
    ff=ImageFont.truetype(str(ROOT/'font/NotoSerifSC.ttf'),n)
    ff.set_variation_by_axes([w])
    return ff
def glyph(im,string,x,y,n,color=iv,w=700,k=3,shadow=True):
    ff=face(n,w);d=ImageDraw.Draw(im)
    box=ff.getbbox('国')
    y-=.5*(box[1]+box[3])
    lengths=[ff.getlength(g)+k for g in string]
    x-=.5*(sum(lengths)-k-(n*.45 if string[-1] in '，。？' else 0))
    for ch,adv in zip(string,lengths):
        if shadow:d.text((round(x+1),round(y+3)),ch,font=ff,fill=(20,12,7,128),stroke_width=2,stroke_fill=(19,15,12,72))
        d.text((round(x),round(y)),ch,font=ff,fill=color)
        x+=adv
def vis(a,b,t,i=.21,o=.19):return ease(a,a+i,t)*(1-ease(b-o,b,t))
@lru_cache(40)
def title(s,sub,kind,n):
    panel=Image.new('RGBA',(1080,300))
    open_=kind in ('open','close');dark=kind in ('blue','sky')
    if sub:
        glyph(panel,sub,532,61,41 if open_ else 39,(113,61,30,255) if dark else gold,680,9 if open_ else 6,not dark)
        if open_:
            d=ImageDraw.Draw(panel)
            for x in (183,787):d.line((x,61,x+92,61),fill=(246,204,133,216),width=2)
    glyph(panel,s,532,185 if sub else 150,n,ink if dark else iv,760 if open_ else 697,4 if open_ else 2,not dark)
    return panel
def over(dst,layer,x=0,y=0,t=1.):
    if t<.005:return
    mask=layer.getchannel('A')
    if t<.999:mask=mask.point([round(v*t) for v in range(256)])
    dst.paste(layer,(int(x),int(y)),mask)
@lru_cache(10)
def mask(kind):
    y=np.arange(1920,dtype=np.float32)
    if kind=='top':v=178*np.clip((650-y)/385,0,1)
    elif kind=='bottom':v=192*np.clip((y-1130)/438,0,1)
    else:v=171*np.exp(-((y-1393)/291)**2)+48*np.clip((y-1300)/620,0,1)
    img=Image.fromarray(np.uint8(v[:,None])).resize(size)
    return img
def shade(dst,k,t):
    if t<.001:return
    m=mask(k)
    if t<.999:m=m.point([round(v*t) for v in range(256)])
    dst.paste((14,11,9),mask=m)
def typeset(dst,t):
    for a,b in [(6.04,9.43),(26.58,34.46),(38.02,41.94),(48.59,61.99)]:
        if a<=t<=b:shade(dst,'top',vis(a,b,t,.24,.16))
    for a,b in [(23.02,26.49),(34.55,37.99)]:
        if a<=t<=b:shade(dst,'bottom',vis(a,b,t,.24,.16))
    for a,b in [(0.,2.5),(66.55,70.)]:
        if a<=t<=b:shade(dst,'open',vis(a,b,t,.08 if a==0 else .32,.24))
    for a,b,s,sub,kind,n in cues:
        if not a<=t<b:continue
        o=vis(a,b,t,.09 if a==0 else .224,.181)
        mid={'sky':166,'blue':241,'top':251,'bottom':1480,'open':1352,'close':1378}[kind]
        if kind=='sky' and sub:mid=169
        over(dst,title(s,sub,kind,n),0,round(mid-150+(1-ease(a,a+.35,t))*12),o)

def ribbon(dst,coords,t,progress=1.,dot=True,width=4):
    if t<.005 or progress<.001:return
    pts=np.asarray(coords,dtype=np.float64)
    length=np.linalg.norm(pts[1:]-pts[:-1],axis=1)
    span=length.sum()*progress
    trace=[pts[0]]
    for (a,b,l) in zip(pts,pts[1:],length):
        if span>=l:trace.append(b);span-=l
        else:
            trace.append(a+(b-a)*(span/max(.001,l)));break
    trace=np.array(trace)
    x,y=np.floor(trace.min(axis=0)-17).astype(int)
    w,h=np.ceil(trace.max(axis=0)+17-[x,y]).astype(int)
    fac=2
    pts=[tuple(p) for p in (trace-[x,y])*fac]
    lay=Image.new('RGBA',(w*fac,h*fac))
    d=ImageDraw.Draw(lay)
    d.line(pts,(46,26,11,185),width=(width+4)*fac,joint='curve')
    d.line(pts,(255,220,156,249),width=width*fac,joint='curve')
    if dot:
        u,v=pts[-1];sz=fac*10
        d.ellipse((u-sz,v-sz,u+sz,v+sz),fill=(255,222,151,255),outline=(52,33,15,235),width=fac*2)
    over(dst,lay.resize((w,h),Image.Resampling.LANCZOS),x,y,t)
@lru_cache(32)
def tag(s,num):
    w=76 if num else 44*len(s)+38
    lay=Image.new('RGBA',(w,80))
    d=ImageDraw.Draw(lay)
    if num:d.ellipse((2,4,w-2,76),fill=(34,25,18,230),outline=(255,219,158,247),width=2)
    else:d.rounded_rectangle((0,5,w-1,75),radius=7,fill=(36,25,16,224),outline=(246,207,144,231),width=2)
    glyph(lay,str(s),w/2,38 if num else 40,46 if num else 42,gold if num else iv,700,0 if num else 2,False)
    return lay
def pointer(dst,s,source,target,o,p=1.,num=False):
    x,y=source;u,v=target
    lay=tag(s,num)
    sign=1 if u>=x else -1
    sx=x+sign*(lay.width/2-3)
    steps=[(sx,y),(u,v)] if abs(v-y)<8 else [(sx,y),(sx+.34*(u-sx),y),(u,v)]
    ribbon(dst,steps,o,p,p>.99,3 if num else 4)
    over(dst,lay,round(x-lay.width/2),round(y-40),o)
def highlight(dst,y,r,opacity):
    if opacity<.005:return
    yrow=np.arange(1920,dtype=np.float32)
    m=np.abs(yrow-y)
    m=np.clip((m-r)/110,0,1)
    m=Image.fromarray(np.uint8(104*opacity*(m*m*(3-2*m))[:,None])).resize(size)
    dst.paste((21,16,11),mask=m)

def draw(dst,t):
    f,z,x,y=framing(t)
    def pt(u,v):return location(f,z,x,y,(u,v))
    def track(k):return pt(*xy(k,f))
    def real(u,v):
        g=1+.117*(1-ease(31,96,f))
        return pt(540+(u-540)*g,960+(v-960)*g)
    if 2.5<=t<13:
        if t<6.2:
            for i,(u,v) in enumerate([(341,682),(341,850),(331,1034),(320,1235),(301,1452),(275,1555)]):
                a=2.667+.419*i;o=vis(a,6.05,t,.16,.30)
                if o<.001:continue
                p=real(u,v)
                pointer(dst,i+1,(97,p[1]),p,o,ease(a,a+.29,t),True)
        if 6<=t<9.63:
            o=vis(6.01,9.60,t,.61,.56)
            p=real(364,1453);q=real(354,1563)
            highlight(dst,(p[1]+q[1])*.5,151,o)
            ribbon(dst,[p,(108,p[1]),(108,q[1]),q],o,ease(6.13,7.07,t))
            if t>6.24:ribbon(dst,[(p[0]-2,p[1]),p],o)
            if t>6.69:over(dst,tag('一层',False),53,(p[1]+q[1])/2-40,vis(6.70,9.39,t,.32,.23))
        if t>=9.62:
            for i,(u,v) in enumerate([(320,1647),(345,1313),(353,1107),(364,908),(372,730)]):
                a=9.84+i*.462;o=vis(a,12.95,t,.19,.29)
                if o<.001:continue
                p=real(u,v)
                pointer(dst,i+1,(97,p[1]),p,o,ease(a,a+.31,t),True)
    if 17.86<=t<26.49:
        if t<23.48:
            for i,(u,v) in enumerate([(401,1466),(410,1193),(416,919),(432,659)]):
                a=17.864+i*.654;o=vis(a,22.99 if i<3 else 23.31,t,.20,.36)
                if o<.001:continue
                p=pt(u,v)
                pointer(dst,i+1,(104,p[1]),p,o,ease(a,a+.35,t),True)
        if t>=23.:
            p=ease(236,324,f)
            pos=pt(430-92*p,661-83*p)
            o=vis(23.08,26.48,t,.55,.25)
            highlight(dst,pos[1],63+65*p,o)
            if o>.008:pointer(dst,'暗层',(133,pos[1]),pos,o,ease(23.22,23.79,t))
    if 26.5<=t<34.5:
        if 27.0<t<32.04:
            L,T,R=(track(k) for k in ('triL','triT','triR'))
            o=vis(27.04,32.04,t,.27,.39)
            # Shift attention beneath the bright foreground rail and onto the structural bay.
            m=Image.new('L',(270,480));d=ImageDraw.Draw(m)
            poly=[(i/4,j/4) for i,j in (L,T,R,L)]
            d.polygon(poly,fill=252);d.line(poly,fill=255,width=22,joint='curve')
            m=m.filter(ImageFilter.GaussianBlur(11)).resize(size,Image.Resampling.BILINEAR)
            a=vis(27.04,32.04,t,.88,.51)
            dst.paste((11,10,8),mask=m.point([round(117*a*(1-i/255)) for i in range(256)]))
            dst.paste(dst.point([min(255,round(1.29*i+7)) for i in range(256)]*3),mask=m.point([round(a*i) for i in range(256)]))
            ribbon(dst,[L,T,R,L],o,ease(27.22,30.04,t),True,5)
            if t>27.45:
                q=(.54*L[0]+.46*T[0],.54*L[1]+.46*T[1])
                pointer(dst,'斜撑',(288,q[1]+35),q,vis(27.61,31.45,t,.3,.35),ease(27.6,28.03,t))
        if 32.03<t<34.36:
            q=track('joint')
            pointer(dst,'柱头',(242,742),q,vis(32.04,34.32,t,.3,.32),ease(32.04,32.49,t))
    if 34.5<=t<38.:
        p=pt(361,302)
        o=vis(34.66,37.99,t,.54,.39)
        highlight(dst,p[1],110,o)
        if t>34.79:pointer(dst,'檐下',(146,p[1]+138),p,vis(34.85,37.99,t,.32,.33),ease(34.82,35.5,t))
    if 41.96<=t<50.5:
        if 41.96<t<45.32:
            q=track('ludou')
            pointer(dst,'栌斗',(153,q[1]+12),q,vis(42.08,45.19,t,.28,.32),ease(42.08,42.63,t))
            r=track('pin');q=(r[0]+4,r[1]+80*z)
            pointer(dst,'短栱',(149,q[1]-84),q,vis(43.17,45.19,t,.28,.32),ease(43.17,43.69,t))
        if 45.15<t<48.63:
            q=track('huagong')
            pointer(dst,'华栱',(144,q[1]+133),q,vis(45.19,48.52,t,.31,.33),ease(45.19,45.68,t))
        if 48.41<t<50.5:
            q=track('pin')
            highlight(dst,q[1],96,vis(48.48,50.52,t,.52,.25)*.69)
            pointer(dst,'木销',(144,q[1]-86),q,vis(48.47,50.51,t,.29,.17),ease(48.47,48.91,t))
    if 50.5<t<55.0:
        if t<53.4:
            q=track('pinClose')
            pointer(dst,'木销',(172,q[1]-70),q,vis(50.51,53.39,t,.19,.37),ease(50.51,50.84,t))
        if t>51.69:
            q=track('hole')
            pointer(dst,'销孔',(803,q[1]+125),q,vis(51.7,54.92,t,.31,.32),ease(51.7,52.17,t))
    typeset(dst,t)
    return dst
if __name__=='__main__':srt()
