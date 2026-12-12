"""释迦塔 · 明层双槽及四重平坐，米制。-Y 为正南，+X 为正东。
每面只持有自己的左角柱。位置来自柱头均值，斜撑、截面、檩位等示意项见说明。
"""
from math import sin,cos,pi,tan
from common import Batch,levels,bracket
import dg

T=tan(pi/8)
C=cos(pi/8)
H=pi/8
MATS=('wood','light','wood','dark','wood','wood','dark','wood','light','wood','wood')
FLOOR=.340
OUT=1.450
# 列分别为额上至承枋底，铺作的第二跳或首跳半径，最外檩距，最外檩上皮高差。
# 柱头与檐部基准分开控制，考虑实形檐椽下面的净高，详见梁架建模说明。
SOCKETS=(
    (1.000,1.336,1.336,1.210),
    (1.465,1.336,1.995,1.823),
    (1.465,1.336,1.995,1.781),
    (1.455,1.336,1.865,1.814),
    (1.219,1.336,1.336,1.508),
    (1.104,.668,.668,1.210),
)

def post(b,x,r,lo,hi,rad,mat,foot=False):
    """把柱脚作为单独物体的原点。同面同类柱之间可以分开调整。"""
    radius=r
    group=b.group
    iscorner=abs(x+r*T)<.001
    part='角柱' if iscorner else ('左平柱' if x<0. else '右平柱')
    slot='外槽' if r>8.5 else '内槽'
    title=('副阶廊柱' if group=='F0' else ('平坐短柱' if group.startswith('A') else ('攒尖短柱' if rad<.17 else '明层主柱')))
    b=Batch(title+' · '+slot+' '+part,group)
    base=lo
    def segment(a,z,radius,m,n=20):
        b.cyl((x,-r,a),(x,-r,z),radius,m,n=n)
    if foot:
        b.box((x,-r,lo+.046),(rad*3.04,rad*3.04,.092),'stone')
        segment(lo+.092,lo+.142,rad*1.43,'stone')
        segment(lo+.142,lo+.183,rad*1.29,'stone')
        segment(lo+.183,lo+.222,rad*1.31,'stone')
        lo+=.222
    if hi<=lo: raise ValueError('柱净高小于零')
    n=48 if rad>.21 else 32
    cuts=((0.,1.0),(.68,.992),(.928,.976),(.99,.957),(1.,.91))
    verts=[(x+rad*k*cos(j*2*pi/n),-r+rad*k*sin(j*2*pi/n),lo+(hi-lo)*t)
           for t,k in cuts for j in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    for i in range(len(cuts)-1):
        for j in range(n):
            a=i*n+j; q=i*n+(j+1)%n
            faces.append((a,q,q+n,a+n))
    b.mesh(verts,faces,mat)
    if foot:
        segment(lo,lo+.024,rad+.010,'dark')
    b.v[:]=[(u-x,v+r,z-base) for u,v,z in b.v]
    for i,ob in enumerate(b.finish(repeat=8)):
        a=pi/4*i;ob.location=(x*cos(a)+r*sin(a),x*sin(a)-r*cos(a),base)
        ob['柱脚标高_m']=base;ob['柱身直径_m']=rad*2
        ob['槽位']=slot;ob['构件类别']=title


def rim(b,r,z,w,h,mat):
    """沿八角拼成环枋，45度交缝与邻面共边。"""
    a=r-w/2; d=r+w/2
    v=[(i*s*T,-s,zz) for zz in (z-h/2,z+h/2) for s,i in ((d,-1),(d,1),(a,1),(a,-1))]
    f=[(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)]
    b.mesh(v,f,mat)

def architrave(b,r,top,small=False):
    h=.132 if small else .162
    rim(b,r,top-h*.5,.438 if small else .53,h,'wood')
    rim(b,r,top-h-.123,.25 if small else .31,.246,'red' if not small else 'dark')
    # 阑额上下口细木线及普拍枋外缘。
    rim(b,r,top-h-.242,.28 if small else .337,.024,'dark')
    rim(b,r,top-h-.046,.26 if small else .324,.033,'paint')
    rim(b,r,top-h+.028,.45 if small else .545,.026,'dark')

def cluster(group,r,p,z,height,jump,inner=False,side=False,scale_x=1.):
    """柱头、补间和角铺分别定位。平柱朝立面法线，角铺朝角平分线。"""
    twin=jump>1.0
    def put(kind,x,a=0.,sx=1.):
        k=kind+('2' if twin else '')
        sy=jump/(1.336 if twin else .668)
        # 角部比平柱多投影 1/cos(22.5°)，使最外散斗接环枋。
        if a: sy/=C
        bracket(group,k,(x,-r,z),a,(sx*scale_x,sy,height/dg.SEAT[k]),repeat=8)
    put('corner',-r*T,-H)
    if not inner:
        put('pillar',-p); put('pillar',p)
    put('inter',0.,sx=.89 if not inner else 1.)
    if side:
        for s in (-1,1): put('inter',s*(p+r*T)/2,sx=.90)

def joinery(b,r,z,jump,h,mat='wood'):
    """上口承枋在斗耳槽内连续绕行，内外各一条，中央一条。"""
    for dr in (-jump,0.,jump):
        rim(b,r+dr,z+h/2,.152,h,mat if dr else 'dark')
    if jump>1.0:
        for dr in (-jump/2,jump/2): rim(b,r+dr,z+.071,.143,.142,'wood')

def beams(b,r,p,inner,z,over=.30,under=.30,w=.282,h=.34):
    """角梁折向内槽角柱；明间轴上的乳栿在内槽通枋上落脚。"""
    b.beam((-(r+over)*T,-r-over,z),(-(inner-under)*T,-inner+under,z),w+.032,h,'wood')
    for x in (-p,0.,p):
        b.beam((x,-r-over,z),(x,-inner+under,z),w*(.78 if not x else 1),h*(.85 if not x else 1),
               'dark' if not x else 'wood')

def wing_shim(b,i,r,z):
    """在平直承枋上逐渐抬高角部支承，按相同的翼角曲线拟合檐椽下皮。"""
    rims=((11.62,18.),(11.30,15.44),(10.94,14.58),(10.50,13.49),(9.94,12.85),(1.11,12.25))
    inner,outer=rims[i]
    rise=(.57,.46,.51,.49,.50,.53)[i]*max(0,1-(outer-r)/min(4.4,outer-inner))**2
    for s in (-1,1):
        for j in range(2,12):
            a,c=sorted((s*j/12,s*(j+1)/12))
            corners=((r+.071,a),(r+.071,c),(r-.071,c),(r-.071,a))
            verts=[(d*T*t,-d,z+(-.014 if not upper else rise*(.26*t**2+.74*abs(t)**5)))
                   for upper in (False,True) for d,t in corners]
            faces=[(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)]
            b.mesh(verts,faces,'wood')

def deck(group,q):
    """明层的地栿、挑梁与拼板，外环廊与殿心铺面分组。"""
    r=q['r']; ri=q['inner']; z=q['z0']; m=q['m']/2; edge=r+OUT
    b=Batch('地栿、挑梁与外缘封板',group)
    for dr in (ri,r,edge-.12): rim(b,dr,z+.127,.236,.254,'dark')
    rim(b,edge-.068,z+.246,.136,.123,'wood')
    rim(b,edge-.040,z+.118,.098,.043,'light')
    rim(b,edge-.047,z+.066,.105,.059,'dark')
    beams(b,r,m,ri,z+.129,OUT-.14,.23,.21,.245)
    # 较小的横向搁栅分布在整面，逐根顺着屋角收短。
    n=round(edge*T/.55)
    for j in range(1,n):
        x=j*edge*T/n
        if abs(x-m)<.21: continue
        end=max(ri+.08,x/T+.145)
        if end>=edge-.12: continue
        for s in [-1,1]:
            b.box((s*x,-(edge-.10+end)/2,z+.176),(.103,edge-.10-end,.157),'wood')
    b.finish(repeat=8)
    b=Batch('环廊铺板',group)
    n=round((edge-ri)/.265)
    for j in range(n):
        d=(edge-ri)/n
        rim(b,ri+d*(j+.5),z+.297,d-.003,.086,MATS[(j*7)%len(MATS)])
    b.finish(repeat=8)
    # 中心独立成组，隐藏时可以俯视平坐中空部位。
    b=Batch('殿心铺板及承枋',group)
    n=round(ri/.30)
    for j in range(n):
        d=ri/n
        rim(b,d*(j+.5),z+.297,d-.003,.086,MATS[(j*5+4)%len(MATS)])
    for dr in (ri*.36,ri*.69): rim(b,dr,z+.127,.185,.254,'wood')
    b.beam((-ri*T,-ri,z+.127),(.0,0.,z+.127),.218,.254,'dark')
    b.finish(repeat=8)

def open_story(i):
    q=levels[i]; r=q['r']; m=q['m']/2; zi=q['z0']; z=q['z1']; group='F'+str(i)
    if i>=2:
        deck(group,q)
        zi+=FLOOR
    h,d,outer,ph=SOCKETS[i]; seat=z+h
    b=Batch('副阶廊柱' if i==0 else '外槽主柱',group)
    for x in (-q['w']/2,-m,m):
        post(b,x,r,zi,z-.162,.235 if i==0 else .26,'red',foot=i<2)
    b.finish(repeat=8)
    b=Batch('外槽阑额、普拍枋',group)
    architrave(b,r,z)
    b.finish(repeat=8)
    cluster(group,r,m,z,h,d,side=i==0)
    b=Batch('承枋、出挑及檐檩',group)
    joinery(b,r,seat,d,min(.155,ph-h))
    if outer>d+.15:
        # 檐下斜出木和端斗为深出檐的轮廓示意。低处在外，后尾向塔心抬升。
        for x in (-r*T,-m,0.,m):
            corner=(x==-r*T)
            def pt(v,u): return (-(r+v)*T if corner else x,-r-v,seat+u)
            b.beam(pt(outer+.205,.085),pt(.38,.438),.171,.192,'wood')
            x1,y1,_=pt(outer,0.)
            b.box((x1,y1,seat+.220),(.33,.264,.108),'dark',-H if corner else 0)
        rim(b,r+outer,z+ph-.053,.195,.106,'wood')
    elif ph-h>.155:
        hh=ph-h-.155
        rim(b,r+outer,seat+.155+hh/2,.205,hh,'dark')
    wing_shim(b,i,r+outer,z+ph)
    b.finish(repeat=8)
    if i==0:
        # 副阶回接一层本体，不另起一层标高。
        b=Batch('副阶回廊搭牵及支承',group)
        root=levels[1]['r']
        beams(b,r,m,root,seat+.286,.11,.04,.249,.267)
        rim(b,root+.31,seat+.025,.24,.277,'dark')
        for x in (-m,0.,m,-root*T):
            b.beam((x,-root-.32,seat+.390),(x,-root-.32,11.515),.18,.22,'wood')
        rim(b,root+.32,11.555,.220,.180,'dark')
        b.finish(repeat=8)
        return
    ri=q['inner']
    hi=min(.870,h*.78)
    cap=seat-hi
    b=Batch('内槽主柱及额枋',group)
    post(b,-ri*T,ri,zi,cap-.132,.277,'red',foot=i==1)
    architrave(b,ri,cap,True)
    b.finish(repeat=8)
    cluster(group,ri,0,cap,hi,.552,inner=True,scale_x=.935)
    b=Batch('乳栿与回廊内外联系',group)
    joinery(b,ri,seat,.552,.149)
    beams(b,r,m,ri,seat+.293,.245,.53,.284,.277)
    b.finish(repeat=8)
    if i==5: top_frame(group,r,ri,seat+.4315)

def mezzanine(i):
    """暗层柱撑和脚下环枋一起运动，平坐铺作以上接本层地栿。"""
    q=levels[i]; prev=levels[i-1]
    r=q['r']; ri=q['inner']; p=q['m']/2
    lo=prev['z1']+SOCKETS[i-1][0]+.5775
    z=prev['zt']; end=q['z0']; group='A'+str(i)
    top=z-.376
    if top-lo<=.75: raise ValueError('暗层净高异常')
    b=Batch('平坐柱脚环枋及联络木',group)
    for radius in (r,ri):
        rim(b,radius,lo-.0755,.38,.151,'dark')
    for t in (-p,p,0):
        b.beam((t,-ri,lo-.076),(t,-r,lo-.076),.281,.148,'wood')
    b.beam((-ri*T,-ri,lo-.076),(-r*T,-r,lo-.076),.317,.148,'wood')
    b.finish(repeat=8)
    b=Batch('平坐内外槽短柱及额枋',group)
    for x in (-r*T,-p,p): post(b,x,r,lo,z-.132,.201,'wood')
    post(b,-ri*T,ri,lo,z-.132,.198,'wood')
    for radial in (ri,r): architrave(b,radial,z,True)
    b.finish(repeat=8)
    b=Batch('弦向斜撑及顶柱',group)
    # 内侧一立两斜或三立。外侧主柱间加顶柱与弦撑。
    def upright(x,d):
        b.beam((x,-d,lo),(x,-d,top),.177,.180,'light')
    upright(0,ri); upright(0,r)
    for s in (-1,1):
        if i<4:
            b.beam((s*(ri*T-.17),-ri,lo+.01),(s*.082,-ri,top),.167,.186,'wood')
        else:
            upright(s*ri*T*.54,ri)
        b.beam((s*(r*T-.165),-r,lo+.014),(s*(p+.158),-r,top),.176,.197,'wood')
    b.finish(repeat=8)
    b=Batch('径向撑架',group)
    mid=(ri+r)*.5
    for u in (ri+.20,r-.20):
        b.beam((-mid*T,-mid,lo-.065),(-u*T,-u,top),.182,.184,'light')
    for x in (-p,p):
        b.beam((x,-ri-.364,lo-.063),(x,-r+.047,top+.055),.167,.199,'wood')
    if i==5:
        for x in (-p,p):
            b.box((x,-r+.122,top-.061),(.258,.25,.25),'dark')
            b.box((x,-r+.100,top+.107),(.46,.35,.146),'wood')
            b.beam((x,-r+.07,top+.252),(x,-ri-.038,top+.252),.256,.176,'dark')
    b.finish(repeat=8)
    b=Batch('平坐斗拱后挡板',group)
    # 避开柱间斜撑，挡板止于平坐斗拱下缘。
    rim(b,r-.338,(z+end-.245)/2,.084,end-z-.245,'wood')
    b.finish(repeat=8)
    seat=end-.183; outer_height=seat-z; inner_height=min(.846,outer_height*.82)
    cluster(group,r,p,z,outer_height,1.250,scale_x=.938)
    cluster(group,ri,0,seat-inner_height,inner_height,.576,inner=True,scale_x=.88)
    b=Batch('平坐承挑枋及里圈垫木',group)
    ht=seat-inner_height-z
    for xx in (-ri*T,0):
        b.box((xx,-ri,z+ht/2),(.485,.412,ht),'wood',-H if xx else 0)
    joinery(b,r,seat,1.250,.183)
    joinery(b,ri,seat,.576,.183)
    b.finish(repeat=8)

def top_frame(group,r,ri,z):
    """顶层八角攒尖。在佛殿上方搭起递收环架，刹座以下收住，中心不贯通其他楼层。"""
    b=Batch('攒尖内架及层层收进的环檩',group)
    def profile(t):
        u=(12.25-t)/(12.25-1.11)
        return 47.40+(53.17-47.40)*u*(.48+.52*u)-.432
    prev=ri
    for j,d in enumerate((ri,4.33,2.60,1.30)):
        v=profile(d)
        rim(b,d,v-.128,.246,.256,'dark')
        if j:
            b.beam((-prev*T,-prev,z-.19),(-d*T,-d,z-.19),.318,.376,'wood')
            rim(b,d,z-.19,.32,.38,'wood')
        if v-.254>z:
            post(b,-d*T,d,z,v-.254,.164,'wood')
            b.beam((0,-d,z),(0,-d,v-.25),.213,.220,'wood')
            if j and v-z>.67:
                b.beam((-prev*T,-prev,z),(-d*T,-d,v-.258),.165,.188,'dark')
        prev=d; z=v
    # 上部承环及刹底的过渡。
    rim(b,1.18,52.898,.461,.30,'wood')
    rim(b,1.16,53.104,.524,.132,'dark')
    b.finish(repeat=8)

def build():
    for i in range(6):
        open_story(i)
        if i>1: mezzanine(i)
