"""院落植物。树冠由折枝、细梢、无贴片的单叶构成。
植株空间位置表达院落尺度，非树种调查。近中远分档复用 3D 网格，叶片与枝条随相机改变遮挡。
"""
from math import pi, sin, cos, sqrt, hypot
from random import Random

TAU=2*pi
GOLD=2.39996323
def _step(p,angle,r,h):
    return (p[0]+r*cos(angle),p[1]+r*sin(angle),p[2]+h)
def _mix(p,q,f):
    return (p[0]+f*(q[0]-p[0]),p[1]+f*(q[1]-p[1]),p[2]+f*(q[2]-p[2]))
def _color(c):
    return tuple((int(c[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)

def _palette():
    import bpy
    from common import mats
    if 'twig' in mats:return
    # 叶片分批控制反射率。一树有阴面、老叶、光下新梢，采用双面漫反射和薄叶透射。
    for key,name,col in [('twig','褐灰粗枝','4B4038'),('shoot','黄灰细枝','665443'),
       ('deep','叶底','233227'),('shade','槐 · 荫','37482E'),('baseleaf','槐 · 老叶','495532'),
       ('pearl','槐 · 青梢','637343'),('top','槐 · 日光','819052'),('fall','叶缘转黄','9C924F'),
       ('fir','柏 · 苍青','314840'),('sage','柏 · 雾绿','496257'),('grassblade','树下 · 短草','76733F'),
       ('straw','树下 · 枯草','958152')]:
        mat=mats[key]=bpy.data.materials.new('庭树 · '+name)
        mat.use_nodes=True;mat.diffuse_color=rgb=_color(col)
        ns=mat.node_tree.nodes;ns.clear();link=mat.node_tree.links.new
        def node(kind,x,y):
            n=ns.new('ShaderNode'+kind);n.location=(x,y);return n
        info=node('ObjectInfo',-630,260)
        scale=node('MapRange',-417,260);scale.inputs[3].default_value=.71;scale.inputs[4].default_value=1.34
        link(info.outputs['Random'],scale.inputs[0])
        mult=node('VectorMath',-181,240);mult.operation='SCALE';mult.inputs[0].default_value=rgb[:3]
        link(scale.outputs[0],mult.inputs['Scale'])
        color=mult.outputs[0]
        if key=='twig':
            co=node('TexCoord',-734,-90)
            uv=node('VectorMath',-530,-90);uv.operation='MULTIPLY';uv.inputs[1].default_value=(5.7,5.7,.49)
            link(co.outputs['Object'],uv.inputs[0])
            noise=node('TexNoise',-321,-67);noise.inputs['Scale'].default_value=3.48;noise.inputs['Detail'].default_value=3.5
            link(uv.outputs[0],noise.inputs[0])
            ramp=node('ValToRGB',-62,-113)
            for element,shade,pos in zip(ramp.color_ramp.elements,('231C19','817261'),(.28,.72)):
                element.position=pos;element.color=_color(shade)
            link(noise.outputs[0],ramp.inputs[0]);color=ramp.outputs[0]
        surf=node('BsdfDiffuse',194,207);link(color,surf.inputs[0]);surf.inputs[1].default_value=.68
        result=surf.outputs[0]
        if key not in ('twig','shoot'):
            trans=node('BsdfTranslucent',190,-26);link(color,trans.inputs[0])
            mix=node('MixShader',442,100);mix.inputs[0].default_value=.18 if key in ('shade','deep','fir') else .26
            link(result,mix.inputs[1]);link(trans.outputs[0],mix.inputs[2]);result=mix.outputs[0]
        out=node('OutputMaterial',692,100);link(result,out.inputs[0])

class Tree:
    def __init__(self,seed,level,style):
        self.v=[];self.f=[];self.keys=[];self.nwood=0
        self.rng=rng=Random(seed)
        self.level=level
        self.style=style
        self.sprigs=[]
        u=rng.uniform
        # 以九米株高为基准，老槐、白榆、杨和侧柏的分枝习惯不同。
        N=(17,14,10)[level];K=(7,5,3)[level]
        R=(3.3,3.08,2.55,3.58,2.7)[style]
        start=(2.28,2.82,1.87,2.19,1.03)[style]
        trunk=[(.0,.0,-.115),(.0,.0,.18)]
        spin=u(0,TAU)
        for i in range(10):
            t=i/9
            a=spin+(.9*t+u(-.32,.32))
            length=(.21+t*.61)*(.40 if style>=4 else 1)
            trunk.append((cos(a)*length,sin(a)*length,start+(7.72-start)*t))
        wr=(.21,.17,.147,.23,.156)[style]
        self.tube(trunk,[wr*1.42,wr*1.13]+[wr*(1-.95*(i/9)**.7) for i in range(10)],
                  (10,6,4)[level],'twig')
        if level==0:
            for i in range(9):
                a=spin+i*GOLD
                self.tube([_step(trunk[1],a,wr*.34,u(.07,.38)),_step(trunk[1],a,wr*1.1,-.06),
                        _step(trunk[1],a,wr*u(1.55,3.4),-.18)],[wr*.69,wr*.47,.013],5,'twig')
        for i in range(N):
            t=(i+u(.1,.84))/N
            begin=trunk[2+int(8.7*t)]
            a=spin+i*GOLD+u(-.52,.52)
            # 树冠上部逐渐内收。侧柏几乎从下层开始分杈。
            if style==4:fra=1-.72*t;Z=2.0+6.16*t
            elif style==2:fra=.9-.59*t**2;Z=3.24+5.28*t
            else:fra=1-.79*t**2.95;Z=(4.01,4.5,3.24,3.52)[style]+(4.25,3.96,5.28,4.22)[style]*t
            length=fra*R*u(.72,1.18)
            Z+=u(-.39,.46)
            end=_step(begin,a,length,max(Z-begin[2],.6))
            knots=[begin]
            for t1 in (.29,.54,.79):
                offset=u(-.37,.37)*(.4+length/5.)
                knots.append(_step(_mix(begin,end,t1),a+1.571,offset,u(-.16,.23)))
            knots.append(end)
            w=wr*(.33+.095*fra)*u(.67,1.06)
            self.tube(knots,[w,w*.72,w*.51,w*.29,w*.04],(6,4,3)[level],'twig')
            for j in range(K):
                a2=a+(-1 if j%2 else 1)*u(.64,1.56)
                t2=.34+.62*(j+u(-.1,.4))/K
                v=t2*4;k=int(v)
                join=_mix(knots[k],knots[k+1],v-k)
                length2=(.57+.52*fra)*u(.73,1.24)*(.78 if style>=2 else 1)
                Z2=u(-.22,.9)+(.27 if style==2 else .04)
                if j==K-1:
                    join=knots[-2];tj=end
                else:tj=_step(join,a2,length2,Z2)
                mid=_step(_mix(join,tj,.61),a2+1.57,u(-.18,.19),u(-.18,.17))
                if level<2:self.tube([join,mid,tj],[w*.38,w*.19,.005],(4,3)[level],'shoot')
                self.twigged(tj,mid,a2,u(.72,1.15),rng.randint(0,2))
        self.nwood=len(self.f)
        for branch in self.sprigs:self.spray(*branch)
    def tube(self,points,rr,n,mat):
        # 楔接式渐细枝，局部坐标系沿轴段转动，末梢端收口。
        k=len(self.v)
        x,y,z=points[0];X,Y,Z=points[-1];x=X-x;y=Y-y;z=Z-z
        r=hypot(x,y);length=hypot(r,z)
        if not length:return
        dx=-y/r if r else 1.;dy=x/r if r else .0
        ex=-dy*z/length;ey=dx*z/length;ez=r/length
        circle=[(cos(TAU*j/n),sin(TAU*j/n)) for j in range(n)]
        for i,((x,y,z),rad) in enumerate(zip(points,rr)):
            self.v.extend((x+rad*(dx*c+ex*s),y+rad*(dy*c+ey*s),z+rad*ez*s) for c,s in circle)
            if i==0:continue
            for j in range(n):
                a=k+j;b=k+(j+1)%n
                self.f.append((a,b,b+n,a+n))
                self.keys.append(mat)
            k+=n
    def twigged(self,top,join,a,r,warm):
        level=self.level;rng=self.rng;u=rng.uniform
        ns=(11,8,6)[level]
        h=r*(.64 if self.style!=2 else .91)
        for j in range(ns):
            axis=a+GOLD*j+u(-.36,.36)
            distance=r*u(.14,.88)
            p=_step(top,axis,distance,h*u(-.64,.83))
            if level==0 and j%2:
                self.tube([_mix(join,top,u(.62,1.)),p],[.009,.002],3,'shoot')
            self.sprigs.append((p,axis,r, warm))
    def spray(self,p,a,r,warm):
        level=self.level;rng=self.rng;u=rng.uniform
        # 密生小叶以不对称四边形近似，外缘由枝梢与片间透空形成，不填体块。
        n=(24,13,8)[level]
        length=(.158,.286,.509)[level]
        rad=(.34,.47,.61)[level]*r
        keys=('deep','shade','shade','baseleaf','baseleaf','pearl','pearl','top','fall')
        if self.style==4:keys=('deep','fir','fir','fir','sage','sage','shade','baseleaf','pearl')
        h=u(-.19,.38)
        warm+=1 if self.style==1 else 0
        for j in range(n):
            t=(j+.5)/n
            q=a+j*GOLD+u(-.43,.43)
            f=rad*sqrt(t)
            x,y,z=_step(p,q,f,rad*(u(-.61,.72)-.42*t))
            az=q+u(-1.45,1.45)
            tx=cos(az);ty=sin(az)
            beta=u(-.95,1.08)+h
            roll=u(-.95,.95)
            l=length*u(.62,1.39);w=l*u(.49,.87)
            ex=tx*cos(beta)*l;ey=ty*cos(beta)*l;ez=sin(beta)*l
            dx=w*(-ty*cos(roll)-tx*sin(beta)*sin(roll))
            dy=w*(tx*cos(roll)-ty*sin(beta)*sin(roll))
            dz=w*cos(beta)*sin(roll)
            k=len(self.v)
            self.v.extend([(x-.46*ex,y-.46*ey,z-.46*ez),
                   (x-.05*ex-.47*dx,y-.05*ey-.47*dy,z-.05*ez-.47*dz),
                   (x+.54*ex+.055*dx,y+.54*ey+.055*dy,z+.54*ez+.055*dz),
                   (x-.11*ex+.53*dx,y-.11*ey+.53*dy,z-.11*ez+.53*dz)])
            self.f.append((k,k+1,k+2,k+3))
            ch=rng.randint(0,5)+warm
            if z<4.8:ch-=1
            self.keys.append(keys[min(8,max(0,ch))])
    def data(self,name):
        from common import mesh_data
        me=mesh_data(name,self.v,self.f,self.keys)
        me.polygons.foreach_set('use_smooth',[True]*self.nwood+[False]*(len(self.f)-self.nwood))
        return me

class Planting:
    def __init__(self,seed):
        _palette()
        self.rng=Random(seed)
        self.trees={}
    def plant(self,x,y,h,width,level=0,style=None,z=0):
        from common import ob,cols,groups
        rng=self.rng
        if style is None:style=rng.choice((0,1,2,3,4) if level==0 else (0,1,2,4))
        key=level,style
        name=('庭树','园林','远巷')[level]+' · '+('槐','榆','杨','老槐','柏')[style]
        if key not in self.trees:
            self.trees[key]=Tree(1012+style*31+level*197,level,style).data(name)
        root=ob(name,self.trees[key],cols['site'],groups['site'])
        root.location=(x,y,z)
        root.rotation_euler.z=rng.random()*TAU
        root.scale=(width/3.64,width/3.64*rng.uniform(.64,1.29),h/9.2)
        return root

def garden(rng):
    from common import Batch
    U=rng.uniform;t=Planting(20211)
    # 两翼主树，树池中留空一部分。单叶宽度相当于一小组复叶。
    for s in (-1,1):
        for i,(y,style) in enumerate([(-20.7,0),(-14.,2),(-6.8,1),(5.8,3),(13.1,4),(20.,0)]):
            if s>0:style=(3,1,4,0,2,1)[i]
            h=U(6.7,15.1)
            t.plant(s*U(33.1,34.8),y+U(-.87,.78),h,h*U(.32,.43),0,style,.077)
        for x,y in [(36.8,30.),(22.,38.),(12.,37.),(16.,52.),(19.,57.)]:
            h=U(7.6,11.1)
            t.plant(s*x,y,h,h*U(.32,.39),1)
        for j in range(19):
            h=U(8.1,14.1)
            t.plant(s*U(45.3,50.9),-25.+4.89*j+U(-1.9,1.9),h,h*U(.29,.42),1)
        # 低矮叶丛、草屑和落叶削弱整块树池的几何轮廓。
        for j in range(15):
            y=U(-21.8,-4) if j<8 else U(4.1,21.6)
            t.plant(s*U(32.65,35.45),y,U(.39,1.16),U(.65,1.2),2,rng.choice((0,4)),.086)
    for j in range(29):
        h=U(8,14.2)
        t.plant(-77.+5.48*j+U(-1.1,1.7),U(76.,82.),h,h*U(.25,.39),1)
    b=Batch('中庭 · 草隙与叶屑','site')
    for sign in (-1,1):
        for i in range(1150):
            x=sign*U(31.57,36.44);y=rng.choice((-1,1))*U(3.12,22.98)
            z=.106;theta=U(0,TAU);r=U(.021,.071);d=U(.036,.20)
            b.mesh([(x-r,y,z),(x+r,y,z),(x+.17*cos(theta),y+.12*sin(theta),z+d)],[(0,1,2)],
                   rng.choice(('grassblade','grassblade','straw','baseleaf')))
    b.finish()
    return t
