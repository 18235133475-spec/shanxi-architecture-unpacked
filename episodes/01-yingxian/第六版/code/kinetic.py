"""Titles for 拆解山西古建. Matte reveals, variable spacing and deliberate accent timing."""
from six import *
import titles as gfx
from titles import face,glyph,over,shade,vis,iv,gold,ink
from PIL import ImageFont
gfx.typeset=lambda *args:None
WARM=(255,208,121,255)
PAPER=(255,249,232,255)
SEAL=(149,47,25,255)
RED=(135,40,15,255)
BLACK=(39,32,25,255)
# start, end, phrase, highlighted segment, super, mode, point size
T=[
(0,2.48,'六道檐，几层塔？','几层塔','山西  ·  应县木塔','opening',97),
(2.54,5.95,'从塔尖往下数','往下数','','sky',76),
(6.03,9.42,'这两道檐，同属第一层','第一层','','top',73),
(9.57,12.97,'往上数门窗，只有五层','五层','','sky',72),
(13.41,17.5,'两层之间，怎么还有一层？','还有一层','塔身拆解   ·   结构示意','sky',64),
(17.57,20.87,'明层之间，藏着四个暗层','四个暗层','','sky',68),
(20.94,23.40,'五明四暗，共九层','九层','','sky',84),
(23.49,26.39,'走进最上面的暗层','暗层','第四、第五明层之间','bottom',78),
(29.69,33.69,'斜撑、立柱和横木','斜撑','暗层内部','top',80),
(33.78,37.41,'围成三角，撑稳塔身','三角','','top',77),
(39.58,42.87,'再往上，谁托着屋檐？','屋檐','第五明层','bottom',73),
(43.11,46.86,'柱头上，有一朵斗拱','斗拱','第五明层   ·   构造示意','top',76),
(46.98,50.14,'栌斗上，先放一层短栱','短栱','','blue',71),
(50.21,53.42,'这根华栱，向檐外伸出','华栱','','blue',72),
(53.54,55.47,'上下两块，怎么对准？','对准','','top',72),
(55.55,57.77,'看这枚小木销','木销','','top',86),
(57.84,61.38,'下端先落进方孔','方孔','','top',79),
(61.46,64.43,'上面的木头对准销头落下','销头','','top',66),
(64.57,66.92,'斗拱合上，木销藏住了','木销','','top',70),
(67.09,71.39,'塔身合拢，四个暗层也藏住了','四个暗层','','sky',61),
(71.66,74.57,'五明四暗，共九层','九层','六道檐，几层塔？','opening',86),
(75.29,80,'拆解山西古建','山西','第一集  ·  应县木塔','end',117)]
T=[(round(a*24)/24,round(b*24)/24,s,focus,sub,k,n) for a,b,s,focus,sub,k,n in T]
def subtitle():
    def stamp(t):
        ms=round(t*1000);s,r=divmod(ms,1000)
        return f'00:{s//60:02}:{s%60:02},{r:03}'
    lines=[]
    for i,(a,b,s,f,u,k,n) in enumerate(T):
        txt=((u+'\n') if u else '')+s
        if k=='end':txt='拆解山西古建\n第一集 · 应县木塔'
        lines.append(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{txt}')
    SRT.write_text('\n\n'.join(lines)+'\n',encoding='utf-8-sig')
@lru_cache(240)
def letter(g,n,c,weight,drop):
    ff=face(n,weight)
    left,top,right,bot=ff.getbbox('国')
    wid=round(ff.getlength(g))
    img=Image.new('RGBA',(wid+20,n+32))
    d=ImageDraw.Draw(img)
    yy=round((img.height-top-bot)/2)
    if drop:
        d.text((11,yy+4),g,font=ff,fill=(13,9,5,176),stroke_width=3,stroke_fill=(12,8,3,85))
    d.text((10,yy),g,font=ff,fill=c)
    return img,wid
@lru_cache(70)
def rubric(s,c,reverse):
    w=46*len(s)+260
    im=Image.new('RGBA',(w,88));d=ImageDraw.Draw(im)
    glyph(im,s,w/2,43,39,c,695,5,reverse)
    for a,b in ((14,102),(w-102,w-14)):
        d.line((a,44,b,44),fill=c,width=2)
        pos=b if a<40 else a
        d.polygon([(pos-5,44),(pos,39),(pos+5,44),(pos,49)],c)
    return im
@lru_cache(80)
def marks(s,f,n,dark,end=False):
    start=s.index(f);stop=start+len(f);data=[]
    for j,c in enumerate(s):
        emp=(start<=j<stop)
        sz=round(n*(1.135 if emp and not end else 1.))
        color=((RED if dark else WARM) if emp and not end else BLACK if dark else PAPER)
        img,w=letter(c,sz,color,862 if emp or end else 755,not dark)
        data.append((img,w,emp))
    return data
@lru_cache(8)
def seal():
    tile=Image.new('RGBA',(80,86))
    d=ImageDraw.Draw(tile)
    d.rounded_rectangle((1,2,78,83),7,fill=(156,46,25,255))
    d.rounded_rectangle((5,6,74,79),4,outline=(255,236,190,228),width=2)
    glyph(tile,'晋',40,42,55,(255,242,204,255),800,0,False)
    return tile
def textmotion(img,t,q):
    a,b,s,f,sub,k,n=q
    dt=t-a;end=k=='end';dark=k in ('sky','blue','end')
    entrance=.44 if end else .275 if a>0 else .195
    exiting=1 if end else 1-ease(b-.189,b,t)
    if exiting<=.003:return
    y={'opening':1416,'sky':163 if not sub else 192,'top':256 if not sub else 298,'bottom':1515,'blue':239,'end':212}[k]
    if sub and not end:
        tag=rubric(sub,(106,56,29,255) if dark else gold,not dark)
        yy=(y-(102 if k=='sky' else 130 if k=='opening' else 108))
        over(img,tag,(1080-tag.width)//2,yy-44+7*(1-ease(0,.36,dt)),ease(0,.24,dt+.045)*exiting)
    if end:
        tag=rubric(sub,(128,48,20,255),False)
        over(img,tag,(1080-tag.width)//2,292+10*(1-ease(.14,.7,dt)),ease(.22,.75,dt))
    data=marks(s,f,n,dark,end)
    gap=(10 if end else 3)+(1-ease(.0,.55 if end else .375,dt))*(12 if end else 6)
    length=sum(w for _,w,_ in data)+(len(s)-1)*gap
    x=(1080-length)/2-(50 if end else 0)+(n*.224 if s[-1] in '？。' else 0)
    left=1080;right=0
    for i,(layer,w,emp) in enumerate(data):
        lag=(i/(len(s)-1))*(.265 if end else .168 if a>0 else .145)
        rise=ease(lag,lag+entrance,dt+(.08 if a==0 else .027))
        height=(1-rise)**2*(38 if end else 26)
        dy=height-9*(1-exiting)
        if emp:
            left=min(left,x);right=max(right,x+w)
            dy-=3.9*math.exp(-((dt-.39-lag)/.096)**2)
        over(img,layer,round(x-10),round(y-layer.height*.5+dy),rise*exiting)
        x+=w+gap
    if end:
        weight=ease(.48,.77,dt)
        tile=seal();over(img,tile,round(x+6),round(y-43-12*(1-weight)),weight)
    elif a in [T[j][0] for j in (0,1,3,6,11,15,20)]:
        m=ease(.235,.55,dt);u=ease(.70,1.24,dt)
        if m>0:
            xx=round(left+2);fin=round(left+(right-left)*m);mid=round(y+n*.7);back=round(left+(right-left)*u)
            if fin>back+2:
                ImageDraw.Draw(img).polygon([(back,mid-2),(fin,mid-4),(fin,mid),(back,mid+3)],fill=(163,60,27) if dark else (246,180,91))
def graphic(img,i):
    t=i/24;v=vt(t)
    if v is not None and v<66.5:gfx.draw(img,v)
    for a,b,k in [(0,2.50,'open'),(6.,9.49,'top'),(23.40,26.5,'bottom'),(29.54,37.49,'top'),(39.52,42.96,'bottom'),(43.02,46.99,'top'),(53.51,67.0,'top'),(71.5,74.72,'open')]:
        if a<=t<=b:shade(img,k,vis(a,b,t,.09 if a==0 else .34,.21))
    for q in T:
        if q[0]<=t<q[1]:textmotion(img,t,q)
    return img
if __name__=='__main__':subtitle()
