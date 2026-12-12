"""应县释迦塔｜独立的八面屋面与上翘翼角。Blender 4.5，长度单位米。
方位：南朝 -Y。ze 为檐口中央瓦沟表面，ztop 为内缘收口。每面持有东侧的一根角梁和一条脊。
依据、图像及未测量项目见 01_参考资料/木材与瓦片/屋面造型依据.md。
仅 _link 需要 Blender。直接用 Python 运行可检查网格、共享前后的三角面与顶点。
"""
from math import pi, tan, sin, cos, sqrt, ceil, hypot
from random import Random
from collections import Counter

K = tan(pi/8)
S, C = sin(pi/8), cos(pi/8)
LIFT = (.57, .46, .51, .49, .50, .53)
COMPASS = ('南','东南','东','东北','北','西北','西','西南')

def corner(i,ze):
    return ze+LIFT[i]


class Batch:
    def __init__(self,name,wood_axis=False):
        self.name,self.wood_axis=name,wood_axis
        self.verts,self.faces,self.ids,self.smooth=[],[],[],[]
    def face(self,f,m,s=False):
        self.faces.append(tuple(f))
        self.ids.append(m)
        self.smooth.append(s)
    def sweep(self,sections,mat,cap=None,smooth=False,split=False):
        """截面绕着前进方向成右手序列，首端倒序封口。"""
        start=len(self.verts)
        n=len(sections[0])
        for sec in sections:
            self.verts.extend(sec)
        if isinstance(mat,str):
            mat=[mat]*(len(sections)-1)
        if split:
            for j in range(n//2-1):
                self.face([start+a for a in (j,n-j-1,n-j-2,j+1)],cap or mat[0])
        else:
            self.face(range(start+n-1,start-1,-1),cap or mat[0])
        for j,m in enumerate(mat):
            k=start+j*n
            for a in range(n):
                p=k+a
                q=k+(a+1)%n
                self.face((p,q,q+n,p+n),m,smooth)
        if split:
            for j in range(n//2-1):
                self.face([len(self.verts)-n+a for a in (j,j+1,n-j-2,n-j-1)],cap or mat[-1])
        else:
            self.face(range(len(self.verts)-n,len(self.verts)),cap or mat[-1])

    def lathe(self,x,y,z,profile,mat,n=12):
        ring=[(cos(j*2*pi/n),sin(j*2*pi/n)) for j in range(n)]
        self.sweep([[(x+r*a,y+r*b,z+h) for a,b in ring] for h,r in profile],mat,smooth=True)

    def studs(self,x,y,z,r,l,mat,n=12,slope=0):
        # +Y，檐面端头，底侧向内收。圆面帽对应瓦当。
        ring=[(r*cos(j*2*pi/n),r*sin(j*2*pi/n)) for j in range(n)]
        self.sweep([[(x+a*sc,y+u-slope*b*sc,z+u*slope+b*sc)
                     for a,b in reversed(ring)] for u,sc in ((0,.91),(.012,1),(l,1))],mat,smooth=True)

def sectors(i,rin,rout,ze,ztop):
    """生成一面实形。瓦垄平行赶向垂脊，角区随脊裁断，避免顶部扇面拉伸。"""
    if not (0<rin<rout and ztop>ze):
        raise ValueError((i,rin,rout,ze,ztop))
    seed=Random(92601+i)
    D=rout-rin
    H=ztop-ze
    W=rout*K
    up=LIFT[i]
    top=(i==5)
    def h(x,d):
        # d 是自外檐向塔心的水平距离。中央檐线平缓，末梢上翘，出檐下段坡度小。
        t=d/D
        rise=H*t*((.48+.52*t) if top else (.56+.44*t))
        f=abs(x)/(K*(rout-d))
        return ze+rise+up*(.26*f**2+.74*f**5)*max(0.,1-d/min(D,4.4))**2
    G=[]
    def batch(name,wood=False):
        ob=Batch(name,wood)
        G.append(ob)
        return ob

    # 屋面实体，上部灰背与下部望板。纵向截面沿 Y，按 Z/X 右手序列。
    bed=batch('望板及瓦背')
    steps=20 if top else 12
    N=24
    sections=[]
    for j in range(steps+1):
        d=D*j/steps
        xs=[(2*k/N-1)*(rout-d)*K for k in range(N+1)]
        sections.append([(x,d-rout,h(x,d)+dz) for dz,xx in ((-.037,xs),(-.155-.095*min(1,max(0,(d-.9)/.68)),reversed(xs))) for x in xx])
    bed.sweep(sections,'dark',split=True)

    # 逐垄独立封闭壳体，筒瓦脊、板瓦沟以连续的折面组成。截面绕 Y。
    tiles=batch('灰瓦 · 筒垄与板瓦沟')
    row=batch('勾头与滴水')
    count=round(2*W/.244)
    P=2*W/count
    # 无压缩扇形瓦。每垄在八角斜脊处截断，仅末端压在脊座下。
    rng=Random(3817+i)
    def cap(xc,z,idx):
        # 卷边圆当，内沿较低，莲瓣纹只在副阶近景做浅浮雕。各当口沿搭接微错。
        slope=H/D*.42+rng.uniform(-.047,.047)
        y=-rout-rng.uniform(.073,.084)
        z+=rng.uniform(-.0045,.0045)
        r=rng.uniform(.070,.075)
        middle=idx>count-16 or idx<16
        kiln=Random(1158+idx)
        close=(not i and middle)
        if close:
            y+=kiln.uniform(-.010,.012)
            z+=kiln.uniform(-.008,.008)
            xc+=kiln.uniform(-.005,.005)
            r*=kiln.uniform(.95,1.047)
        yaw=kiln.uniform(-.092,.10) if close else 0.
        def xy(u,v,w):return (xc+u,y+w-v*slope+u*yaw,z+v+w*slope)
        n=24 if i==0 and middle else 18 if i==0 else 10
        q=[(sin(2*pi*j/n),cos(2*pi*j/n)) for j in range(n)]
        # 局部折回形成微凹的阴纹和前缘，细轮廓依靠实体遮挡。
        profile=((.002,.66),(-.006,.77),(-.009,.87),(-.005,.96),(.004,1.),(.026,.99),(.087,.93))
        if i:profile=((.002,.71),(-.005,.85),(.006,1.),(.082,.92))
        if not i and middle:
            # 细小的磕痕在烧造口沿，不改变瓦垄位置。各节绕圆周错相。
            age=Random(6481+idx)
            j0=age.randrange(n)
            depth=age.uniform(.028,.118)
            if idx%4==0:depth=.243
            if idx%5==3:depth=.169
            radius=age.uniform(1.21,2.4)
            wear=[age.uniform(-.021,.027)+depth*max(0,1-min(abs(j-j0),n-abs(j-j0))/radius)
                  for j in range(n)]
            # 缺口沿进深后缩，露出不规则的胎芯。与浅浮雕独立磨耗。
            rim=[[xy(a*r*(rad-w*amp),b*r*(rad-w*amp),d+.065*w*amp+age.uniform(-.0013,.0013))
                  for (a,b),w in zip(q,wear)]
                 for (d,rad),amp in zip(profile,(.44,.47,.71,.88,1.,.43,0.))]
        else:
            rim=[[xy(a*r*rad,b*r*rad,d) for a,b in q] for d,rad in profile]
        row.sweep(rim,'tile2' if rng.random()<.23 else 'tile',smooth=True)
        if i:return
        phase=rng.uniform(-.3,.3)
        n2=32 if middle else 24
        # 八瓣共用圆底，莲房用凸起的中心表示，大小只作轮廓表现。
        part=[]
        fray=Random(4673+idx)
        # 相邻勾头保留莲瓣母题，各自随烧造和风化留下不同的浮雕高度。
        relief=(.77,.18,.47,.90,.20,.63,.89,.43,.57,.35,.76,.26,.49)[idx%13] if middle else 1.
        tips=[fray.uniform(.66,1.04) for j in range(8)]
        if idx%3==1 or idx%3==2:
            j0=fray.randrange(8)
            tips[j0]=.27;tips[(j0+1)%8]=.54
        for w,scale,flute in ((-.011,.22,0),(-.008,.51,.145),(.005,.565,.122)):
            ring=[]
            for j in range(n2):
                th=2*pi*j/n2+phase
                amp=tips[round(8*j/n2)%8] if middle else 1.
                r0=r*(scale+flute*cos(8*(th-phase))*relief)*(.34+.66*amp)
                front=.002+(w-.002)*(relief*amp if w<0 else 1.)
                ring.append(xy(r0*sin(th),r0*cos(th),front))
            part.append(ring)
        row.sweep(part,'tile' if middle and idx%4 in (0,1) else 'tile2',smooth=True)
        if middle and relief>.25:
            hh=.020*relief
            row.studs(xc,y-hh,z,.010*fray.uniform(.80,1.45),max(.014,hh+.005),'tile',10,slope)
    def drip(x,z):
        # 尖滴水先收肩再落尖，文饰用略凸的边带压一圈。
        d=rng.uniform(-.058,-.047)
        hh=rng.uniform(.103,.115)
        poly=[(-.057,.009),(.057,.009),(.056,-.026),(.044,-hh*.54),(.019,-hh*.79),
              (.005,-hh),(-.005,-hh),(-.019,-hh*.79),(-.044,-hh*.54),(-.056,-.026)]
        if i:poly=[poly[k] for k in (0,1,2,4,5,6,7,9)]
        else:
            wear=Random(1197+k)
            slope=wear.uniform(-.126,.111)
            chip=wear.uniform(.011,.033) if k%3==1 else wear.uniform(0,.009)
            poly=[(u+wear.uniform(-.002,.002),v+slope*u+(chip if j in (5,6) else 0))
                  for j,(u,v) in enumerate(poly)]
            d+=wear.uniform(-.009,.009)
        row.sweep([[(x+u*f,-rout+e,z+(v+.03)*f-.03) for u,v in poly] for e,f in
                   ((d,.90),(d+.008,1.),(.026,1.)) if i==0 or e!=d],'tile')
        if i==0 and k%4!=0:
            row.sweep([[(x+u*f,-rout+e,z+(v+.03)*f-.03) for u,v in poly] for e,f in
                        ((d-.003,.56),(d+.003,.67))],'tile2',smooth=True)
    for k in range(count):
        xc=-W+(k+.5)*P
        xmax=abs(xc)+P*.5
        # x 最远端在屋面内不出界，近端到垂脊的最大余隙不超过一瓦。
        end=min(D,(W-xmax+.12)/K)
        if end<.025: continue
        tint=seed.uniform(-.0035,.0035)
        profile=[(-.5,.002),(-.26,.013),(-.19,.059),(0,.093),(.19,.059),(.26,.013),(.5,.002),(.5,-.046),(-.5,-.046)]
        if i==0:
            profile=[(-.5,.002),(-.26,.013),(-.22,.035),(-.17,.055),(-.091,.069),
                     (0,.074),(.091,.069),(.17,.055),(.22,.035),(.26,.013),(.5,.002),(.5,-.046),(-.5,-.046)]
        nstep=max(2,ceil(end/(.445 if top else .39)))
        ds=[(-.025,.002)]
        colors=[]
        limit=3 if i==0 else 12
        for j in range(1,nstep+1):
            d=end*j/nstep
            d=d+rng.uniform(-.024,.024) if j<nstep and d>.17 and end-d>.17 else d
            ds.append((d,rng.uniform(-.003,.003)))
            colors.append('tile2' if seed.random()<.24 else 'tile')
            # 檐口附近保留搭接高差，远处改由分段与材质变化表达。
            if j<nstep and j<=limit:
                ds.append((d+.014,.014))
                colors.append('tile')
        sects=[]
        for d,rib_height in ds:
            rib=tint+rib_height
            sec=[]
            for a,z in profile:
                x=xc+a*P
                stop=min(D,(W-abs(x))/K)
                di=(d+.025)*(stop+.025)/(end+.025)-.025
                sec.append((x,di-rout,h(x,di)+z+(rib if z>0 else 0)))
            sects.append(sec)
        tiles.sweep(sects,colors)
        # 保留搭接处阴影，阴阳瓦横断面用圆滑法线。
        nj=len(profile)
        for j in range(1,len(ds)):
            for k0 in range(1,nj-4):
                tiles.smooth[len(tiles.smooth)-1-j*nj+k0]=True
        z=h(xc,0)
        cap(xc,z+.007,k)
        if k<count-1:
            x=xc+P*.5
            drip(x,h(x,0))

    # 连檐、瓦口枋和小连檐沿各檐曲线压边。沿 X 的局部材向。
    fascia=batch('瓦口板与大小连檐')
    def cross_member(g,d,level,width,depth,m,n=28,clip=.015):
        sections=[]
        for j in range(n+1):
            a=j*2/n-1
            sections.append([(a*((rout-y)*K-clip),y-rout,h(a*((rout-y)*K-clip),y)+level+dz)
                        for y,dz in ((d-width/2,-depth/2),(d+width/2,-depth/2),(d+width/2,depth/2),(d-width/2,depth/2))])
        g.sweep(sections,m)
    cross_member(fascia,.034,-.105,.10,.125,'dark')
    cross_member(fascia,.174,-.178,.105,.084,'red')
    cross_member(fascia,.76,-.277,.17,.145,'wood')
    cross_member(fascia,.78,-.337,.182,.039,'dark')
    # 飞椽方头，檐椽圆头，角区斜排。长向转作局部 X，便于程序木纹。
    flying=batch('方头飞椽',True)
    main=batch('圆檐椽',True)
    nc=round(2*W/.324)
    for k in range(nc):
        a=(2*k+1)/nc-1
        x0=(W-.206)*a
        mat=seed.choice(['wood','wood','dark','wood','red'])
        def x_val(d):
            # 前端半扇形发散，后段平行，过渡至角梁。
            return x0-a*min(1.7,d)*K*(.15+.80*abs(a)**3)
        prof=[(-.062,.068),(.062,.068),(.062,-.068),(-.062,-.068)]
        if i==0:
            prof=[(-.055,.068),(.055,.068),(.062,.061),(.062,-.061),(.055,-.068),
                  (-.055,-.068),(-.062,-.061),(-.062,.061)]
        def sec(d,zoff,pts):
            x=x_val(d)
            return [(x+u,d-rout,h(x,d)+zoff+v) for u,v in pts]
        lead=.046+rng.uniform(-.011,.011)
        drop=-.228+rng.uniform(-.005,.005)
        flying.sweep(([sec(lead-.006,drop,[(x*.926,y*.93) for x,y in prof])] if i==0 else [])+
                     [sec(d,zo,prof) for d,zo in ((lead,drop),(.79,-.222),(min(1.55,D),-.203))],
                     mat,'dark' if rng.random()<.53 else 'wood')
        # 由望板随坡至垂脊或内缘，为控制面数，直段间折线拟合。
        end=min(D,(W-.19-abs(x_val(1.7)))/K)
        if end<.87: end=.87
        segments=max(2,ceil((end-.73)/1.29))
        nr=14 if i==0 else 8
        profile=[(.091*sin(2*pi*j/nr),.091*cos(2*pi*j/nr)) for j in range(nr)]
        ss=[sec(.73+(end-.73)*j/segments,-.375 if j==0 else -.341,profile) for j in range(segments+1)]
        if i==0:ss.insert(0,sec(.722,-.375,[(x*.94,y*.94) for x,y in profile]))
        main.sweep(ss,mat,'dark' if rng.random()<.46 else 'wood',True)
    # 顺角梁，右侧一脊。前进方向(-S,C,0)，局部侧向(cos22.5,sin22.5,0)。
    cornerwood=batch('角梁与子角梁',True)
    crest=batch('垂脊 · 座与横筒')
    nose=batch('脊端轮廓')
    def hip(d,u=0,dz=0):
        return ((rout-d)*K+C*u, -rout+d+S*u, h((rout-d)*K,d)+dz)
    def swept_corner(g,arr,w,depth,mat):
        if i==0 and g is cornerwood:
            # 角梁端头保留方形，两侧小收分及下棱稍多的磨损。尾部原位。
            outline=[(-.5,.339),(-.457,.453),(-.354,.5),(.301,.5),
                     (.436,.47),(.492,.389),(.5,.233),(.5,-.236),(.467,-.369),
                     (.405,-.442),(.319,-.479),(.181,-.5),(-.228,-.5),
                     (-.31,-.472),(-.39,-.44),(-.452,-.357),(-.492,-.245),(-.5,-.166)]
            d0,l0=arr[0]
            age=Random(277 if mat=='dark' else 540)
            def end_ring(off,k,dip,chip):
                result=[]
                for j,(u,v) in enumerate(outline):
                    # 外露下角雨蚀，四边内缩不等，端面略偏斜。悬点及后部轴向不动。
                    opening=max(0.,1.-off/.077)
                    erosion=opening*((.088 if j in (8,9,10) else .03) if mat=='wood'
                                     else (.095 if j in (14,15,16) else .025))
                    skew=.013*u-.035*v+.012
                    du=u*w*(k-erosion)+age.uniform(-chip,chip)
                    dv=v*depth*(k-erosion)+dip+age.uniform(-chip,chip)
                    result.append(hip(d0+off+opening*skew,du,l0+dv))
                return result
            sections=[end_ring(0.,.849,.008,.005),end_ring(.014,.945,.004,.004),
                      end_ring(.054,.993,.001,.0032)]
            for d,level in arr[1:]:
                sections.append([hip(d,u*w,v*depth+level) for u,v in outline])
            g.sweep(sections,mat)
            return
        if i==0 and g is crest:
            # 在近角露出灰背的直角处收边，保留原有脊座高度。
            outline=[(-.50,.33),(-.456,.5),(.46,.5),(.50,.34),
                     (.50,-.375),(.457,-.5),(-.47,-.5),(-.50,-.34)]
            d0,l0=arr[0]
            rings=[(d0,l0,.884),(d0+.019,l0,1)]+[(d,lev,1) for d,lev in arr[1:]]
            local=Random(848+int(1000*depth))
            g.sweep([[hip(d,a*w*k+local.uniform(-.004,.004),b*depth*k+level+local.uniform(-.004,.004))
                      for a,b in outline] for d,level,k in rings],mat)
            return
        g.sweep([[hip(d,a*w,b*depth+level) for a,b in ((-.5,.5),(.5,.5),(.5,-.5),(-.5,-.5))] for d,level in arr],mat)
    # 从正角向外挑半米，保持同一角向。
    depths=[D*j/steps for j in range(steps+1)]
    swept_corner(cornerwood,[(-.22,-.406)]+[(d,-.431) for d in depths],.32,.32,'dark')
    swept_corner(cornerwood,[(-.376,-.216),(-.15,-.262),(.55,-.285),(min(2.2,D),-.316)],.256,.218,'wood')
    # 灰陶叠脊，分足、腰、扣脊；顶部八脊在刹座下收口。
    advance=[-.13]+depths
    swept_corner(crest,[(d,.113) for d in advance],.405,.16,'ridge')
    swept_corner(crest,[(d,.232) for d in advance],.291,.128,'tile2')
    swept_corner(crest,[(d,.292) for d in advance],.355,.043,'ridge')
    crest.sweep([[hip(d,.111*sin(j*pi/5),.326+.116*cos(j*pi/5)) for j in range(10)] for d in advance],
                'ridge',smooth=True)
    # 低伏脊头。按兽首常见的眉弓、吻端和角冠关系组织曲面，非对现存雕饰逐件复刻。
    carving=Random(12082)
    def part(arr,material,n=12,flat=False,slant=0.):
        if i:
            nose.sweep([[hip(d,u+w*sin(j*2*pi/n),z0+t*cos(j*2*pi/n)) for j in range(n)]
                        for d,u,z0,w,t in arr],material,smooth=True)
            return
        # 陶胎斜削，口角与额头留数处转折。各截面有一致的外轮廓，不作球状拼接。
        rr=[carving.uniform(.935,1.058) for j in range(n)]
        rings=[]
        for d,u,z0,w,t in arr:
            ring=[]
            for j in range(n):
                amp=rr[j]*carving.uniform(.977,1.026)
                dx=w*sin(2*pi*j/n)*amp
                dz=t*cos(2*pi*j/n)*amp+slant*dx
                ring.append(hip(d,u+dx,z0+dz))
            rings.append(ring)
        nose.sweep(rings,material,smooth=True)
    part([(d,0,z0,w,t) for d,w,z0,t in
        ((-.362,.064,.243,.035),(-.351,.111,.239,.061),(-.329,.128,.251,.084),
         (-.271,.127,.256,.093),(-.246,.134,.269,.123),(-.193,.155,.313,.159),
         (-.103,.169,.342,.178),(-.024,.167,.386,.163),(.068,.113,.401,.107),(.183,.091,.392,.055))],
         'ridge',20 if i==0 else 12)
    # 下颌和颌缝。局部细线靠遮挡而非绘制。
    part([(-.36,0,.174,.067,.009),(-.318,0,.165,.116,.025),(-.248,0,.175,.124,.038),
          (-.168,0,.215,.116,.044)],'ridge')
    part([(-.351,0,.185,.092,.008),(-.32,0,.183,.122,.018),(-.225,0,.189,.12,.021)],'tile')
    for s in (-1,1):
        part([(d,s*u,z0,w,t) for d,u,z0,w,t in
             ((-.18,.101,.425,.046,.052),(-.129,.121,.478,.051,.055),(-.048,.128,.52,.047,.055),
              (.013,.134,.566,.036,.038),(.101,.144,.594,.019,.022),(.15,.138,.605,.005,.005))],'ridge')
        if i==0:
            # 鼻翼收方，眼窝内陷，以斜削眼皮代替圆珠状外凸瞳孔。
            part([(-.397,s*.055,.262,.025,.009),(-.388,s*.06,.264,.049,.026),
                  (-.351,s*.062,.266,.064,.042),(-.297,s*.06,.268,.055,.055)],
                 'ridge',8,True,.23*s)
            part([(-.401,s*.062,.254,.019,.006),(-.397,s*.062,.255,.033,.009),
                  (-.383,s*.061,.256,.029,.014)],'tile',7,True,.33*s)
            part([(-.29,s*.094,.352,.044,.024),(-.268,s*.104,.358,.065,.039),
                  (-.215,s*.105,.367,.076,.058),(-.161,s*.106,.377,.061,.057)],
                 'tile',9,False,.32*s)
            part([(-.299,s*.094,.349,.018,.006),(-.296,s*.098,.35,.035,.015),
                  (-.281,s*.099,.35,.041,.021),(-.25,s*.096,.36,.037,.024)],
                 'ridge',8,True,.38*s)
            part([(-.309,s*.033,.360,.017,.008),(-.299,s*.083,.385,.069,.022),
                  (-.253,s*.121,.409,.067,.034),(-.196,s*.151,.437,.048,.024),
                  (-.13,s*.166,.459,.035,.018),(-.061,s*.174,.48,.008,.006)],
                 'ridge',8,True,.47*s)
            part([(-.286,s*.075,.317,.031,.008),(-.257,s*.113,.329,.051,.014),
                  (-.19,s*.143,.354,.032,.011),(-.125,s*.166,.38,.029,.006)],
                 'ridge',7,True,.30*s)
            # 颊上卷草顺脊展开，削浅两末梢，留疏密变化。
            for j in range(3):
                part([(-.263+j*.019,s*.116,.257+j*.035,.019,.009),
                      (-.187,s*.127,.268+j*.037,.058-j*.005,.029),
                      (-.113,s*.149,.298+j*.037,.041,.022),
                      (-.046+j*.036,s*.156,.355+j*.041,.024,.013),
                      (.001+j*.027,s*.158,.385+j*.046,.007,.004)],'tile2',8,True,.41*s)
            part([(-.372,s*.044,.214,.031,.007),(-.351,s*.078,.211,.052,.015),
                  (-.301,s*.118,.212,.035,.014),(-.233,s*.132,.221,.012,.009)],'ridge',9,True)
            part([(-.375,s*.044,.196,.034,.005),(-.353,s*.083,.19,.049,.011),
                  (-.294,s*.116,.194,.025,.008),(-.199,s*.125,.213,.015,.007)],'tile',7,True)
    if i==0:
        part([(-.407,0,.274,.016,.008),(-.387,0,.288,.053,.015),(-.34,0,.304,.048,.034),
              (-.28,0,.343,.035,.04),(-.171,0,.436,.046,.052),(-.086,0,.492,.043,.065),
              (.074,0,.537,.014,.023)],'ridge',9,True)
        # 扣脊沿坡分节，局部补厚弧沿，使垂脊不再像一条连续水管。
        for j in range(1,int(D/.374)):
            d=j*.374+rng.uniform(-.025,.025)
            crest.sweep([[hip(t,.118*sin(j*pi/10),.325+.124*cos(j*pi/10)) for j in range(20)]
                       for t in (d-.012,d+.012)],'tile2',smooth=True)

    # 翼角风铎。铎口折回，底侧可以看见空腔、舌和悬丝。末 16 顶点为风叶，供单独摆动。
    bell=batch('风铎 · 铃体与风叶')
    def make_bell(x,y,z,scale,az):
        def shape(profile,mat='bronze',n=32):
            bell.lathe(x,y,z,[(a*scale,b*scale) for a,b in profile],mat,n if i==0 else min(n,13))
        def small_ring(z0,rad,rod,n,m,theta):
            ca,sa=cos(theta),sin(theta)
            # 两个半弧在同一位置收口，铸环用闭合轮廓，背缘留暗缝。
            rings=[]
            for j in range(n+1):
                a=(2*pi-.012)*j/n
                ring=[]
                for k in range(m):
                    b=2*pi*k/m
                    u=(rad+rod*cos(b))*cos(a)*scale
                    v=rod*sin(b)*scale
                    q=(z0+(rad+rod*cos(b))*sin(a))*scale
                    ring.append((x+u*ca-v*sa,y+u*sa+v*ca,z+q))
                rings.append(ring)
            bell.sweep(rings,'bronze',smooth=True)
        shape([(-.724,.005),(-.219,.005)],'dark',10)
        shape([(-.064,.009),(.023,.009)],'dark',10)
        small_ring(-.086,.049,.009,22 if i==0 else 9,8 if i==0 else 4,az)
        small_ring(-.166,.045,.009,22 if i==0 else 9,8 if i==0 else 4,az+pi/2)
        # 内腔自内顶往下，经过唇口再回到肩部。
        shape([(-.233,.028),(-.257,.069),(-.293,.082),(-.343,.088),
               (-.413,.11),(-.468,.134),(-.501,.14),(-.513,.141),(-.515,.150),
               (-.51,.156),(-.496,.158),(-.483,.156),(-.471,.148),(-.442,.134),
               (-.411,.121),(-.352,.101),(-.302,.095),(-.273,.093),(-.246,.084),
               (-.226,.069),(-.216,.049),(-.212,.028),(-.198,.023)],'bronze',40)
        if i==0:
            # 铎口铸唇和肩上的窄棱，不向两端添加封盖，以免遮住内腔。
            sections=[
               [(-.351,.101),(-.347,.1065),(-.343,.107),(-.34,.105),(-.334,.100)],
               [(-.447,.135),(-.441,.14),(-.435,.139),(-.428,.129)],
               [(-.302,.094),(-.297,.10),(-.292,.098),(-.287,.093)]]
            for mid,rad in ((-.474,.150),(-.357,.103),(-.325,.098),(-.256,.090)):
                sections.append([(mid-.0028,rad-.002),(mid-.0012,rad+.0016),
                                 (mid+.0009,rad+.0013),(mid+.0022,rad-.002)])
            for section in sections:
                first=len(bell.verts)
                for dz,r in section:
                    bell.verts.extend((x+cos(j*pi/20)*r*scale,y+sin(j*pi/20)*r*scale,z+dz*scale)
                                      for j in range(40))
                for k in range(len(section)):
                    for j in range(40):
                        a=first+40*k;b=first+40*((k+1)%len(section));jj=(j+1)%40
                        bell.face((a+j,a+jj,b+jj,b+j),'bronze',True)
        else:
            shape([(-.351,.104),(-.345,.107),(-.34,.105),(-.334,.102)])
            shape([(-.447,.135),(-.441,.14),(-.435,.139),(-.428,.131)])
            shape([(-.302,.097),(-.297,.10),(-.292,.098),(-.287,.095)])
        shape([(-.575,.012),(-.565,.021),(-.545,.033),(-.529,.028),(-.513,.018)],'dark',16)
        shape([(-.739,.009),(-.721,.015),(-.708,.01)],'bronze',12)
        # 薄铜叶沿铅垂略有扭转。保留四个截面的顺序供形态键使用。
        blade=[]
        for dz,w,twist,off in ((-1.086,.005,.117,-.004),(-.904,.079,.046,.002),
                               (-.838,.075,-.010,-.0009),(-.72,.009,0.,0.)):
            ca,sa=cos(az+twist),sin(az+twist)
            blade.append([(x+(ca*dx-sa*dy+off)*scale,y+(sa*dx+ca*dy)*scale,z+dz*scale)
                          for dx,dy in ((-w,-.0031),(w,-.0031),(w,.0031),(-w,.0031))])
        bell.sweep(blade,'bronze')
    make_bell(*hip(-.263,0,-.314),1.0,pi/8+.11)
    # 较小的一只在角梁旁的檐椽下，避免正对角梁时两铎投影重叠。
    xx=(W-.206)*((2*(nc-4)+1)/nc-1)
    make_bell(xx,-rout+.105,h(xx,.105)-.284,.83,pi/8-.43)
    return G


def _link(parent,collection,mats,i,batches):
    import bpy
    made=[]
    for b in batches:
        mesh=bpy.data.meshes.new('檐%02d｜%s'%(i,b.name))
        verts=[(y,-x,z) for x,y,z in b.verts] if b.wood_axis else b.verts
        mesh.from_pydata(verts,[],b.faces)
        keys=list(dict.fromkeys(b.ids))
        for key in keys: mesh.materials.append(mats[key])
        mesh.polygons.foreach_set('material_index',[keys.index(k) for k in b.ids])
        mesh.polygons.foreach_set('use_smooth',b.smooth)
        mesh.update()
        if i and b.name.startswith('灰瓦'):
            a=mesh.attributes.new('瓦沟积垢','FLOAT','POINT')
            # 按每一垄瓦的九点横断面给积垢系数，两侧收口自然衔接。
            weights=(.94,.77,.11,.0,.13,.77,.94,.90,.90)
            assert len(verts)%9==0
            a.data.foreach_set("value",[weights[j%9]*(.9+.08*sin(x*8.12+z*2.46)) for j,(x,y,z) in enumerate(verts)])
        for j,a in enumerate(COMPASS):
            ob=bpy.data.objects.new('檐%d.%s｜%s'%(i,a,b.name),mesh)
            collection.objects.link(ob)
            ob.parent=parent
            ob.rotation_euler.z=pi*j/4+(pi/2 if b.wood_axis else 0)
            ob['构件组']=b.name
            ob['屋面序']=i
            ob['共享网格']='八面共用；单面修改前请将该网格独立化'
            made.append(ob)
    return made

def build(parent,collection,mats,i,rin,rout,ze,ztop):
    return _link(parent,collection,mats,i,sectors(i,rin,rout,ze,ztop))

def check(i,rin,rout,ze,ztop):
    batches=sectors(i,rin,rout,ze,ztop)
    nt=0
    for b in batches:
        edges=Counter((a,c) for f in b.faces for a,c in zip(f,f[1:]+f[:1]))
        assert all(n==1 and edges[c,a]==1 for (a,c),n in edges.items()),b.name
        assert all(b.verts[a]!=b.verts[c] for (a,c) in edges),b.name
        vol=0
        for f in b.faces:
            a,b0,c=b.verts[f[0]]
            for j in range(1,len(f)-1):
                p,q,r=b.verts[f[j]]
                u,v,w=b.verts[f[j+1]]
                vol+=a*(q*w-r*v)+b0*(r*u-p*w)+c*(p*v-q*u)
        assert vol>0,(b.name,vol)
        nt+=sum(len(f)-2 for f in b.faces)
    return nt

if __name__=='__main__':
    for i,params in enumerate(((11.62,18.,9.15,12.15),(11.30,15.44,13.824,16.72),
        (10.94,14.58,22.57,25.5),(10.50,13.49,31.321,34.21),(9.94,12.85,39.603,42.375),(1.11,12.25,47.40,53.17))):
        print('sector',i,check(i,*params),'tris')
