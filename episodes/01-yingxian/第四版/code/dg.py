"""释迦塔铺作构造实验。米制，+X 顺枋，-Y 出檐，+Z 向上。

pillar 以第五层外槽柱头为样本。inter / corner 为第五层补间、转角关系示意。
加后缀 2 选用下层多跳示意。研究及非实测项见 01_参考资料/斗拱。
Blender 之外可以 python3 dg.py 检查各网格封闭性及有向体积。
"""
from math import pi, tan,sin,cos
from collections import Counter
from itertools import product

SEAT = {'pillar': 1.104, 'inter': 1.104, 'corner': 1.104,
        'pillar2': 1.472, 'inter2': 1.472, 'corner2': 1.472}
JUMP = .668
CLEAR = .00075       # 动画的装配余量，非实测
# 体素仅用于沿真实切口边界作网格布尔。无采样或体素化精度损失。
def _solid(L,W,H,voids,extra_x,extra_z,warp):
    axes=[{-L/2,L/2,*extra_x},{-W/2,W/2},{0,H,*extra_z}]
    for b in voids:
        for d,(lo,hi) in enumerate(((-L/2,L/2),(-W/2,W/2),(0,H))):
            axes[d].update(n for n in b[2*d:2*d+2] if lo<n<hi)
    A,B,C=[sorted({round(c,8) for c in ab}) for ab in axes]
    def mids(p): return [(a+b)*.5 for a,b in zip(p,p[1:])]
    filled=set()
    for (i,u),(j,v),(k,w) in product(enumerate(mids(A)),enumerate(mids(B)),enumerate(mids(C))):
        if not any(a<u<b and c<v<d and e<w<f for a,b,c,d,e,f in voids):
            filled.add((i,j,k))
    vmap={}; verts=[]; faces=[]
    def vertex(i,j,k):
        key=(i,j,k)
        if key not in vmap:
            vmap[key]=len(verts)
            verts.append(warp(A[i],B[j],C[k]))
        return vmap[key]
    for cell in sorted(filled):
        for dim in range(3):
            for s in (-1,1):
                n=list(cell); n[dim]+=s
                if tuple(n) in filled: continue
                face=[]
                for da,db in ((0,0),(1,0),(1,1),(0,1)):
                    q=list(cell); q[dim]+=int(s>0)
                    q[(dim+1)%3]+=da; q[(dim+2)%3]+=db
                    face.append(vertex(*q))
                faces.append(face if s>0 else face[::-1])
    return verts,faces

def _ease(x,knots):
    if x<=knots[0][0]: return knots[0][1]
    for (a,v),(b,w) in zip(knots,knots[1:]):
        if x<=b: return v+(w-v)*(x-a)/(b-a)
    return knots[-1][1]

def pieces(kind='pillar', detail=True):
    """Pure mesh descriptors for independent inspection. Vertex origin at bottom centre."""
    if kind not in SEAT: raise ValueError('未知铺作类别 '+kind)
    inter=kind.startswith('inter'); corner=kind.startswith('corner')
    twin=kind.endswith('2'); fine=detail and kind=='pillar'
    parts=[]
    def make(name,L,W,H,z,move,material='wood',x=0,y=0,axis='X',holes=(),curve=None,
             bell=None,bevel=.003,role='栱',pin=False,camber=False):
        # curve = (start distance from centre, height at end of soffit).
        extra_x=set(); extra_z=set()
        if curve:
            start,lift=curve
            profile=[(j/19,(j/19)**2.33) for j in range(20)] if detail else [(0,0),(.57,.255),(1,1)]
            extra_x.update(s*(start+t*(L/2-start)) for s in (-1,1) for t,_ in profile)
        if bell:
            foot,neck=bell
            if fine and len(parts) not in (11,13):
                seed=len(parts)*5.44
                foot+=.029*sin(seed)
                neck*=1+.081*cos(seed)
            bellshape=[(j/14,1-(1-j/14)**(1.52+.31*sin(len(parts)*5.31) if fine and len(parts) not in (11,13) else 1.32)) for j in range(15)] if detail else [(0,0),(1,1)]
            extra_z.update(neck*t for t,_ in bellshape)
        if pin: extra_z.update((.055*H,.91*H))
        if camber:
            extra_x.update([-.36*L,-.28*L,.28*L,.36*L])
        if corner and axis=='X' and not bell:
            extra_x.update(p-x for p in (-.292,.292) if abs(p-x)<L/2)
        def bend(a): return max(0.,abs(a)-.292)*tan(pi/8)
        def warp(u,v,w):
            if curve:
                h=_ease((abs(u)-start)/(L/2-start), profile)*lift
                w+=h*max(0.,1-w/(H*.75))
            if bell:
                s=foot+(1-foot)*_ease(w/neck,bellshape)
                # 下口内壁不随斗欹收窄。
                keep=.024 if H<.20 else .052
                def taper(f,b):
                    return f if abs(f)<=keep else f+(-1 if f<0 else 1)*(abs(f)-keep)/(b-keep)*b*(s-1)
                u=taper(u,L/2); v=taper(v,W/2)
            if camber:
                w*=1-.66*_ease(abs(u)/L,[(0,0),(.28,0),(.36,.55),(.5,1)])
            if pin:
                r=_ease(w/H,[(0,.954),(.055,1),(.91,1),(1,.89)])
                u*=r; v*=r
                # Local X is the vertical grain of a dowel after rotation about Y.
                return (w-H/2,v,-u)
            if corner and axis=='X' and not camber:
                if bell: v+=bend(x+u)-bend(x)
                else: v+=bend(x+u)
            return (u,v,w-H/2)
        verts,faces=_solid(L,W,H,holes,extra_x,extra_z,warp)
        if corner and axis=='X' and bell: y+=bend(x)
        rot=(0,-pi/2 if pin else 0,pi/2 if axis=='Y' else 0)
        parts.append(dict(name=name,role=role,verts=verts,faces=faces,
                          xyz=(x,y,z+H/2),euler=rot,delta=(0,0,move),
                          material=material,bevel=bevel if detail else 0.))
    def lap(center,width,level,top):
        return (center-width/2-CLEAR,center+width/2+CLEAR,-2,2,
                level if top else -1,2 if top else level+CLEAR/2)
    def hole(cx,dx,dy,lo,hi):
        return (cx-dx/2-CLEAR,cx+dx/2+CLEAR,-dy/2-CLEAR,dy/2+CLEAR,lo,hi)
    def pinpair(label,a,b,axis,at,interface,dn,up,travel):
        for s in (-1,1):
            x,y=(s*at,0) if axis=='X' else (0,s*at)
            make(label+('甲' if s<0 else '乙'),a,b,dn+up,interface-dn,
                 travel,'light',x,y,axis,bevel=.0017,role='销',pin=True)
    def cup(label,x,y,z,travel,slot=.172,flat=False,peg=False,mat='dark'):
        # 平盘斗无斗耳。散斗保留顺枋的通槽和两侧斗耳。
        holes=[] if flat else [(-1,1,-slot/2,slot/2,.1095,.30)]
        if peg: holes.append(hole(0,.037,.034,-.01,.032))
        make(label,.296,.291,.1095 if flat else .1835,z,travel,mat,x,y,
             holes=holes,bell=(.694,.0735),role='斗',bevel=.0035)
    # 栌斗、补间驼峰。柱头栌斗的底卯保留为空，普拍枋及其栽销在展示范围外。
    base=.095 if inter else 0.
    bed=(.290 if twin else .220)
    if inter:
        make('驼峰',1.138,.215,.095,0,0,'wood',camber=True,role='垫木')
    W0=.422 if inter else (.578 if corner else .549)
    H0=(.439 if twin else .367)-base
    t1=.176 if corner else (.161 if inter else .170)
    t2=t1+.003
    cuts=[(-1,1,-t1/2-CLEAR,t1/2+CLEAR,bed-base,1),
          (-t2/2-CLEAR,t2/2+CLEAR,-1,1,bed-base,1)]
    if fine: cuts.append(hole(0,.086,.086,-.01,.094))
    make('栌斗 · 十字口',W0,W0-.004,H0,base,.03 if inter else 0,'wood',
         holes=cuts,bell=(.69,(bed-base)*.66),role='斗',bevel=.0054)
    # 端部的销孔用真实盲孔表示。未检测的外跳按里跳对称示意。
    X=.307; Y=.304
    if not twin:
        short=.367-bed
        for axis,L,at,t,other,mv in [('X',.765 if inter else .980,X,t1,t2,.165),
                                       ('Y',.47 if inter else .973,Y,t2,t1,.298)]:
            holes=[lap(0,other,short/2,axis=='X')]
            if fine:
                holes.extend(hole(s*at,.090,.066,short-.071,.22) for s in (-1,1))
                pinpair('栽销 · '+('泥道' if axis=='X' else '华栱'),.090,.066,
                        axis,at,.367,.070,.083,.404)
            T=axis=='Y' and inter
            make(('出跳垫木' if T else '华栱短栱') if axis=='Y' else '泥道短栱',
                 L,t,short,bed,mv,'dark' if axis=='X' else 'wood',axis=axis,
                 holes=holes,curve=None if T else (L*.373,.088),bevel=.0034)
    # 第一层横栱和出跳。四周小斗要落在栱端平面上。
    h0=.626-(bed if twin else .367)
    z0=.626-h0
    r=.344 if inter and not twin else JUMP
    first_x=.570 if inter else .661
    for axis,L,at,t,other,mv in [('X',1.344 if inter else 1.528,X,t1,t2,.509),
                                  ('Y',r*2+.197,Y,t2,t1,.682)]:
        holes=[lap(0,other,h0*.44,axis=='X')]
        if fine:
            holes.extend(hole(s*at,.090,.066,-.01,.084) for s in (-1,1))
            if axis=='X':
                holes.extend(hole(s*first_x,.037,.034,h0-.042,h0+.01) for s in (-1,1))
                pinpair('散斗底销',.037,.034,'X',first_x,.626,.041,.031,.678)
        start=.340 if inter and axis=='Y' and not twin else (.312 if twin else .478)
        make('泥道栱' if axis=='X' else ('角华栱' if corner else '华栱 · 一跳'),
             L,t,h0,z0,mv,'wood',
             axis=axis,holes=holes,curve=(start,h0*.49),bevel=.004)
    for s in (-1,1):
        cup('散斗 · 泥道'+('左' if s<0 else '右'),s*first_x,0,.626,.798,
            slot=.174,peg=fine,mat='wood')
        cup(('交互斗' if twin or inter else '平盘斗')+(' · 外' if s<0 else ' · 里'),
            0,s*r,.626,.806,flat=True,mat='dark')
    # 暗栔缩进两边斗欹，翼形端部作阶梯状收口。
    c=first_x-.152
    make('暗栔',2*c+.034,.150,.1095,.626,.785,'dark',holes=[
        (c,.90,-1,1,.040,1),(-.90,-c,-1,1,.040,1)],role='垫木')
    # 二、三层。局部梁头保留穿过横栱的相贯槽，不补出跨越全廊的乳栿。
    pitch=.368
    levels=2 if twin else 1
    for n in range(levels):
        last=n==levels-1
        z=.7355+n*pitch
        radial=JUMP*2 if twin else JUMP
        ys=[-r,0,r] if not n else [-radial,-r,0,r,radial]
        fw=.212 if last else .176
        row_t=.162
        heights=.259 if last else .2585
        depth=.117
        offset=.901+n*.35
        for i,y in enumerate(ys):
            center=y==0
            span=1.79 if center else (1.067 if last else 1.217)
            if inter and not twin and not center: span=.918
            nm=('柱头枋节段 · 隐刻慢栱' if center else
                ('令栱' if last else '瓜子栱')+(' · 外' if y<0 else ' · 里'))
            if center and not last: nm='慢栱'
            if not center and inter and not twin: nm='翼形栱'
            make(nm,span,row_t,heights,z,offset,'wood',
                 y=y,holes=[lap(0,fw,depth,True)],
                 curve=None if center and last else (span*(.442 if center else .21),.120),
                 bevel=.0038)
            cx=span/2-.104
            for s in (-1,1):
                if n==0 and twin and not center: cx=.445 if corner else .421
                cup('散斗 · %d-%d%s'%(n+2,i+1,'甲' if s<0 else '乙'),
                    s*cx,y,z+heights,offset+.245,mat='wood')
            if not last:
                make('栱心垫木',2*(cx-.153),.150,.1095,z+heights,offset+.23,
                     'dark',y=y,role='垫木')
        profile=None
        if twin and not last:
            profile=(.829,.118)
        make('乳栿头 · 节段' if last else '华栱 · 二跳',
             2*radial+.281,fw,heights,z,offset+.144,'wood',axis='Y',
             holes=[lap(y,row_t,depth,False) for y in ys],curve=profile,
             bevel=.004,role='梁' if last else '栱')
        if not last:
            for s in (-1,1):
                cup('平盘斗 · 二跳',0,s*radial,z+heights,offset+.245,flat=True)
        if inter and not twin:
            for s in (-1,1):
                cup('平盘斗 · 补间二跳',0,s*radial,z+heights,offset+.245,flat=True)
    return parts

def build(parent, collection, mats, kind='pillar',detail=True):
    """Return [(Blender object, (0,0,dz)), ...]. Add a common 0-1 multiple to location."""
    import bpy
    made=[]
    for i,p in enumerate(pieces(kind,detail)):
        name='%s.%02d_%s'%(kind,i+1,p['name'])
        me=bpy.data.meshes.new('材_'+name)
        me.from_pydata(p['verts'],[],p['faces'])
        me.update()
        obj=bpy.data.objects.new(name,me)
        collection.objects.link(obj)
        obj.parent=parent
        obj.location=p['xyz']
        obj.rotation_euler=p['euler']
        obj['部类']=p['role']
        obj['拆分高度_m']=p['delta'][2]
        mat=mats.get(p['material'],mats.get('wood'))
        if mat is not None: me.materials.append(mat)
        if p['bevel']:
            b=obj.modifiers.new('刨削边缘','BEVEL')
            b.width=p['bevel']*(.84+(i*27%13)*.035); b.segments=4
            b.limit_method='ANGLE'; b.angle_limit=.17; b.harden_normals=True
            b.use_clamp_overlap=True
            sb=obj.modifiers.new('细木作','SUBSURF');sb.subdivision_type='SIMPLE';sb.levels=0;sb.render_levels=2
            tx=bpy.data.textures.new('手刨痕'+str(i),'CLOUDS');tx.noise_scale=.036;tx.noise_depth=2
            ds=obj.modifiers.new('棱角微损','DISPLACE');ds.texture=tx;ds.texture_coords='LOCAL';ds.strength=.00192 if p['role']=='销' else .00221
            n=obj.modifiers.new('平整木面','WEIGHTED_NORMAL')
            n.keep_sharp=True
        made.append((obj,p['delta']))
    return made

def check():
    """各个网格每边必须由一对反向边构成，体积必须为正。"""
    for kind in SEAT:
        for fine in (False,True):
            pp=pieces(kind,fine)
            for p in pp:
                a=p['verts']; f=p['faces']
                assert len(set(a))==len(a),p['name']
                edges=Counter((i,j) for face in f for i,j in zip(face,face[1:]+face[:1]))
                assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items()),p['name']
                vol=0.
                for q in f:
                    x,y,z=a[q[0]]
                    for k in range(1,len(q)-1):
                        r,s,t=a[q[k]]; u,v,w=a[q[k+1]]
                        vol+=x*(s*w-t*v)+y*(t*u-r*w)+z*(r*v-s*u)
                assert vol>0,p['name']
            print(kind,'detail' if fine else 'base',len(pp),'pieces',sum(len(p['faces']) for p in pp),'quads')
if __name__=='__main__': check()
