"""佛宫寺院落，坐北朝南。竖向取 Shi 2024，轮廓按汪盈 2021 与影像规整。
台基、边廊、后殿与种植分组可关闭。避免把环境简化体作为建筑测绘资料。
"""
from common import Batch
from math import sin, cos, pi, atan2, hypot, tan
from random import Random

Z1 = 1.605
Z2 = 3.635
H = 20.3
U = 17.735
P = pi*.5

def xy(x,y,a):
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)

def stepped_ring(upper):
    # 顺着南边自西向东行进。外挑部分与本层台面共用外轮廓。
    loop=[]
    for i in range(4):
        if upper:
            w=U*tan(pi/8)
            edge=[(-w,-U)]
            if i!=2:
                size,reach=(4.3,21.45) if i==0 else (3.9,20.7)
                edge.extend([(-size,-U),(-size,-reach),(size,-reach),(size,-U)])
            edge.append((w,-U))
        else:
            size,reach=(7.65,H+6.11) if i==0 else (6.75,H+4.35)
            edge=[(-H,-H),(-size,-H),(-size,-reach),(size,-reach),(size,-H)]
        loop.extend(xy(x,y,i*P) for x,y in edge)
    return loop

def stone_base(upper,rng):
    loop=stepped_ring(upper)
    b=Batch('上台明 · 八角三出月台' if upper else '下台明 · 方台四出月台','base')
    z0,z1=(Z1,Z2) if upper else (-.04,Z1)
    n=len(loop)
    vs=[(x,y,z) for z in [z0,z1] for x,y in loop]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    b.mesh(vs,fs,'stone2')
    for j,(x,y) in enumerate(loop):
        u,v=loop[(j+1)%n]
        a=atan2(v-y,u-x)
        length=hypot(v-y,u-x)
        def unit(d,r,z):
            return (x+d*cos(a)+r*sin(a),y+d*sin(a)-r*cos(a),z)
        def block_row(bot,top,nom,r,choice):
            start=0.
            while start<length-.05:
                end=start+rng.uniform(.68,1.36)*nom
                if end>length-.5*nom: end=length
                depth=r+rng.uniform(-.009,.009)
                b.box(unit((start+end)*.5, depth*.5-.01,(bot+top)*.5),
                     (end-start-.012,depth,top-bot-.011),rng.choice(choice),a)
                start=end
        block_row(z0,z0+.25,1.47,.168,['stone','stone2'])
        nc=5 if upper else 4
        step=(z1-z0-.45)/nc
        for k in range(nc):
            bot=z0+.25+k*step
            block_row(bot,bot+step,1.02,.118,['stone','stone','stone','stone2'])
        block_row(z1-.20,z1,1.62,.205,['stone'])
        # 下台明边缘的临时防护按剪影处理，南侧留踏道出入口。
        if not upper:
            if j in (1,3): continue
            lo=3.22 if j==4 else .11
            hi=length-(3.22 if j==0 else .11)
            count=max(2,round((hi-lo)/2.35))
            for k in range(count+1):
                t=lo+(hi-lo)*k/count
                b.box(unit(t,-.13,z1+.465),(.077,.077,.945),'dark',a)
                b.box(unit(t,-.13,z1+.086),(.156,.156,.172),'stone',a)
                if k<count:
                    dt=(hi-lo)/count
                    for dh in [.42,.85]:
                        b.box(unit(t+dt*.5,-.13,z1+dh),(dt,.039,.042),'dark',a)
        # 上台明临边为轻木栏，退至望柱中线。踏道正对的三段不封口。
        if upper and length>5:
            edge_steps=max(2,round(length/1.86))
            for t in range(edge_steps+1):
                c=length*t/edge_steps
                b.box(unit(c,-.087,z1+.466),(.102,.103,.94),'red',a)
                b.box(unit(c,-.087,z1+.970),(.131,.127,.07),'dark',a)
                if t<edge_steps:
                    half=length/edge_steps*.5
                    for zz,w in ((.19,.069),(.72,.091),(.846,.057)):
                        b.box(unit(c+half,-.087,z1+zz),(2*half,w,w),'red',a)
                    for dd in (-.54,0,.54):
                        b.box(unit(c+(1+dd)*half,-.087,z1+.45),(.051,.06,.50),'red',a)
    if upper:
        for s in [-1,1]:
            b.box((s*4.32,-19.12,2.614),(.17,2.39,2.043),'stone2')
    b.finish()

def stairs():
    b=Batch('月台踏道 · 垂带与扶手','base')
    def flight(x,y,a,z0,z1,run,width,count):
        # 局部 +Y 沿上行方向，+X 沿踏面。
        def at(u,d,z):
            r,s=xy(u,d,a)
            return x+r,y+s,z
        tread=run/count
        h=(z1-z0)/count
        for i in range(count):
            z=h*(i+1)
            b.box(at(0,(i+.5)*tread,z0+z*.5),(width,tread-.001,z),'stone2',a)
            b.box(at(0,(i+.465)*tread,z0+z-.039),(width+.014,tread+.028,.083),'stone',a)
        for s in (-1,1):
            u=s*(width*.5+.108)
            # 实心垂带与斜扶手
            vs=[at(dx,dy,dz) for dx in (u-.113,u+.113)
                for dy,dz in [(0,z0),(run,z0),(run,z1+.136),(0,z0+.136)]]
            b.mesh(vs,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],'stone')
            for j in range(5):
                p=at(u,j*run/4,z0+(z1-z0)*j/4+.56)
                b.box(p,(.105,.105,.96),'red',a)
            for dz in (.38,.972):
                b.beam(at(u,0,z0+dz),at(u,run,z1+dz),.078,.082,'red')
    for s in (-1,1):
        flight(s*9.33,-26.25,0,0,Z1,5.76,2.83,12)
        for q in (0,1,3):
            w,run,d,wide=(4.3,4.98,19.10,1.96) if q==0 else (3.9,4.1,19.2,1.64)
            x,y=xy(s*(w+run+.076),-d,q*P)
            flight(x,y,(q+s)*P,Z1,Z2,run,wide,13)
    for x in (-1.36,1.36):
        b.box((x,-26.565,.815),(1.02,.097,1.23),'tile')
        b.box((x,-26.615,.823),(.917,.021,1.125),'stone2')
    b.finish()

def square(rng):
    b=Batch('中庭 · 条石铺地与散水','site')
    b.box((0,0,-.212),(92.,141.,.38),'paving')
    # 近塔与主轴间条石。铺缝另由下层深色底面透出。
    for k in range(-52,40):
        y=(k+.5)*.91
        for j in range(-23,23):
            x=(j+.25+.5*(k%2))*1.66
            if abs(x)<19.4 and abs(y)<19.7: continue
            if abs(x)>33 and y<-21: continue
            if abs(x)>25 and y<-26: continue
            if y<-33 and abs(x)>13: continue
            mat='paving' if rng.random()<.80 else 'stone2'
            b.box((x,y,-.022+rng.uniform(-.001,.001)),(1.648,.898,.044),mat)
    for s in (-1,1):
        for x in (12.84,13.06):
            b.box((s*x,-48.,-.01),(.18,39.5,.048),'stone')
        for k in range(2):
            x=s*(30.8-k*.45)
            b.box((x,0.,-.005),(.405,60.,.044),'stone')
        # 两翼树池及石边
        for y,w in ((-13.,20.),(13.,20.)):
            b.box((s*34,y,.04),(5.,w,.128),'grass')
            for j in (-1,1):
                b.box((s*34+j*2.57,y,.06),(.19,w+.37,.18),'stone')
                b.box((s*34,y+j*(w*.5+.096),.06),(5.08,.194,.18),'stone')
    b.finish()

def surrounding_halls():
    b=Batch('院落衬景 · 垣墙与后院殿庑','site')
    def wall(x,y,angle,l,h):
        for z,w,dep,mat in ((h/2,.48,h,'red'),(.31,.54,.66,'stone2'),
                             (h-.01,.72,.18,'tile'),(h+.126,.44,.157,'tile')):
            b.box((x,y,z),(l,w,dep),mat,angle)
        n=round(l/4.2)
        for j in range(n+1):
            dx,dy=xy(l*(j/n-.5),0,angle)
            b.box((x+dx,y+dy,h*.5),(.51,.69,h),'red',angle)
            b.box((x+dx,y+dy,.41),(.63,.75,.87),'stone2',angle)
    for s in (-1,1):
        wall(s*42.5,-3.,P,137.,2.8)
        wall(s*24.,34.3,0,36.,3.05)
        wall(s*31.,54.2,P,40.,2.94)
    wall(0,74.,0,62.5,2.95)

    def hall(x,y,a,w,d,h,rise,bays):
        def local(t,r,z):
            dx,dy=xy(t,r,a)
            return (x+dx,y+dy,z)
        def box(t,r,z,sizes,mat):
            b.box(local(t,r,z),sizes,mat,a)
        box(0,0,.27,(w+1.4,d+1.35,.65),'stone')
        box(0,.22,h/2,(w-.26,d-1.76,h-.05),'red')
        for j in range(bays+1):
            t=w*(j/bays-.5)
            for s in (-1,1):
                b.cyl(local(t,s*d*.5,.6),local(t,s*d*.5,h-.31),.215,'red',10)
                box(t,s*d*.5,.66,(.57,.57,.22),'stone2')
                box(t,s*d*.5,h-.59,(.8,.51,.25),'wood')
                box(t,s*d*.5,h-.33,(1.48,.47,.19),'dark')
                box(t,s*d*.5,h-.24,(.52,1.24,.25),'wood')
            if j<bays:
                tx=t+w/bays*.5
                box(tx,-d*.5+1.029,h*.48+.3,(w/bays-.39,.18,h-.94),'dark')
                for k in range(8):
                    box(tx+(k-3.5)*(w/bays-.53)/7.,-d*.5+.887,h*.48+.30,
                        (.081,.127,h-.9),'wood')
                for z in (.89,1.77,h-.38):
                    box(tx,-d*.5+.871,z,(w/bays-.29,.15,.12),'wood')
        for s in (-1,1):
            box(0,s*d*.5,h-.105,(w+.76,.38,.34),'dark')
            box(0,s*d*.5,h-.758,(w+.37,.31,.204),'paint')
        # 两坡曲面及戗角，屋脊略低于木塔下檐视线。
        half=w*.5+1.33
        span=d*.5+1.58
        # 实心山墙收住屋盖下方的缝，选取坡面上与墙线相交的剖面。
        N=12
        cross=[(-d*.5,h-.09),(d*.5,h-.09)]
        for i in range(N+1):
            r=d*(.5-i/N)
            v=abs(r)/span
            cross.append((r,h+rise*max(0.,1-v)**1.55+.171))
        n=len(cross)
        vs=[local(t,r,z) for t in (-w*.5+.06,w*.5-.06) for r,z in cross]
        fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        b.mesh(vs,fs,'dark')
        for sign in (-1.,1.):
            def surface(u,v):
                corner=abs(u)**7*v**2
                return local(u*(half-.59*(1-v)**2),sign*v*span,
                    h+rise*max(0.,1-v)**1.55+.51*corner+.175)
            Nx,Ny=20,6
            vs=[surface(2*i/Nx-1,j/Ny) for j in range(Ny+1) for i in range(Nx+1)]
            fs=[]
            for j in range(Ny):
                for i in range(Nx):
                    ix=j*(Nx+1)+i
                    f=(ix,ix+1,ix+Nx+2,ix+Nx+1)
                    fs.append(f if sign>0 else f[::-1])
            b.mesh(vs,fs,'tile')
            for i in range(Nx):
                p=surface(2*i/Nx-1,1)
                q=surface(2*(i+1)/Nx-1,1)
                b.beam(p,q,.21,.29,'tile')
                b.beam((p[0],p[1],p[2]-.21),(q[0],q[1],q[2]-.21),.17,.18,'dark')
            for t in (-1.,1.):
                for j in range(Ny):
                    b.beam(surface(t,j/Ny),surface(t,(j+1)/Ny),.26,.42,'tile')
            # 檐下出椽
            n=int(w/.38)
            for j in range(n):
                u=2*(j+.5)/n-1
                e=surface(u,1.01)
                r=surface(u,.678)
                b.beam((r[0],r[1],r[2]-.27),(e[0],e[1],e[2]-.23),.145,.16,'dark')
        box(0,0,h+rise+.29,(2*half-.67,.49,.48),'tile')
        for endpoint in (-1,1):
            t=endpoint*(half-.52)
            box(t,0,h+rise+.63,(.45,.47,.48),'tile')
            b.beam(local(t,0,h+rise+.76),local(t-.33*endpoint,0,h+rise+1.13),.23,.22,'tile')
    hall(0,62.6,0,22.,11.,5.74,3.34,5)
    hall(0,34.3,0,11.8,5.,4.18,2.21,3)
    for s in (-1,1):
        hall(s*27.,51.5,-s*P,22.5,5.6,4.27,2.06,7)
        hall(s*39.65,13.,-s*P,24.,5.,3.82,1.94,7)
    b.finish()

def trees(rng):
    # 从同一批树的网格中取实例，庭内外共享。
    import grove,importlib
    importlib.reload(grove)
    grove.stand=grove.garden(rng)


def build():
    rng=Random(1056)
    stone_base(False,rng)
    stone_base(True,rng)
    stairs()
    square(rng)
    surrounding_halls()
    trees(rng)
