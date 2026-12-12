"""寺外的灰瓦民居。取院落尺度关系作为远景，街道、树种和建筑年代均为示意。"""
from common import *
from random import Random

def build():
    rng=Random(102)
    b=Batch('寺外 · 灰瓦院落与老树','site')
    U=rng.uniform
    pick=rng.choice
    half=pi*.5
    # 青砖、旧筒瓦与草木分色。院内亮石坪止于墙边，寺外巷道路面低于石坪。
    b.box((0,0,-.35),(1500,1500,.15),'grass')
    for s in (-1,1):
        b.box((s*192,96,-.1),(299,396,.22),'grass')
        b.box((s*49,3,.021),(6,166,.012),'dirt')
    b.box((0,184,-.10),(85,220,.22),'grass')
    b.box((0,85,.021),(98,6,.012),'dirt')
    import grove as planted
    trees=planted.stand if hasattr(planted,'stand') else planted.Planting(633)
    density=Random(267)
    def grove(x,y,h,r):
        trees.plant(x,y,h,r,2)

    def roof(x,y,w,d,h,z,a,front):
        def at(u,v,t):return x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),t
        wall=pick(('stone2','stone2','paving','dirt','stone'))
        tile=pick(('tile','tile','tile2','ridge'))
        b.box(at(0.,0.,h*.5),(w,d,h),wall,a)
        e=w*.5+.58;f=d*.5+.65
        # 各山墙封闭，两坡略带收曲。每端沿 y,z 的正绕向朝局部 +X。
        section=[(-f,h-.09),(f,h-.09),(f,h+.12),(.47*f,h+.12+.40*z),(0,h+.12+z),
                 (-.47*f,h+.12+.40*z),(-f,h+.12)]
        n=len(section)
        v=[at(xx,yy,zz) for xx in (-e,e) for yy,zz in section]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        b.mesh(v,faces,tile)
        b.box(at(0.,0.,h+z+.16),(2*e+.24,.274,.238),'ridge',a)
        for sign in (-1,1):
            # 房檐下分开窗洞，门楣上方保持连续砖带。
            n=max(2,round(w/2.55))
            for j in range(n):
                if sign!=front and (j%2==0):continue
                t=w*((j+.5)/n-.5)
                b.box(at(t,sign*(d*.5+.04),h*.55),(.60*w/n,.109,h*.36),'black',a)
            if sign==front:
                b.box(at(.0,sign*(d*.5+.06),h*.861),(w+.065,.204,.106),'ridge',a)
        b.box(at(0,front*(d*.5+.075),h*.33),(1.22,.18,h*.66),'dark',a)
        if h>3.4 and rng.random()<.69:
            b.box(at(w*.4,-.45,h+z),(.45,.45,1.38),'stone2',a)
            for s in (-1,1):
                b.box(at(s*w*.33,front*(d*.5+.29),h*.49),(.17,.17,h),'red',a)
    def flat(x,y,sx,sy):
        # 宅院内错落的平顶小楼、女儿墙和屋面小构件。
        floors=pick([1,2,2,2,3])
        h=floors*U(2.81,3.26)
        mat=pick(['brick','stone2','white','stone','stone','paving'])
        b.box((x,y,h/2),(sx,sy,h),mat)
        b.box((x,y,h+.066),(sx+.40,sy+.40,.15),pick(['paving','asphalt','ridge']))
        for z in (-1,1):
            b.box((x+z*(sx-.1)*.5,y,h+.25),(.15,sy,.5),mat)
            b.box((x,y+z*(sy-.1)*.5,h+.25),(sx,.15,.5),mat)
        n=max(2,int(sx/2.65))
        for floor in range(floors):
            for j in range(n):
                b.box((x+sx*((j+.5)/n-.5),y-sy*.50-.06,h*(floor+.54)/floors),
                    (sx*.55/n,.13,1.52),'black')
        b.box((x-.27*sx,y+.28*sy,h+.79),(sx*.21,sy*.26,1.31),mat)
        if rng.random()<.48:
            b.box((x+sx*.26,y-.16*sy,h+.62),(2.2,1.26,.94),'asphalt')

    def court(x,y):

        # 北房、东西厢房和倒座围合，各户留出门洞，巷间保留间断的小块空地。
        w=U(19.2,23.1);d=U(19.8,23.)
        L=w*.5;D=d*.5
        b.box((x,y,.032),(w,d,.034),pick(('paving','stone2','dirt')))
        main=U(5.4,6.74)
        t=rng.random()
        if t<.18:
            flat(x,y+D-main*.5-.24,w-U(1.4,5.),main)
        elif t<.39:
            roof(x-5.,y+D-main*.5-.24,w*.44,main,U(3.1,4.3),U(1.3,2.1),0,-1)
            flat(x+5.3,y+D-main*.5-.24,w*.406,main-.45)
        else:
            roof(x,y+D-main*.5-.24,w-.8,main,U(3.1,4.3),U(1.3,2.1),0,-1)
        side=pick((-1,1))
        for s in (-1,1):
            b.box((x+s*L,y,1.04),(.32,d,2.08),'stone2')
            b.box((x+s*L,y,2.09),(.48,d,.19),'tile')
            if s==side or rng.random()<.33:
                width=U(3.28,4.91)
                length=d-main-U(2.86,5.67)
                roof(x+s*(L-width*.5-.21),y+D-main-1.56-length*.5,length,width,
                     U(2.55,3.39),U(.94,1.52),half,s)
            else:
                grove(x+s*U(4.6,7.),y-2.5,U(6.3,10.5),U(2.6,4.35))
        for dx in (-1,1):
            b.box((x+dx*(.5*L+.87),y-D,1.02),(L-1.74,.32,2.04),'stone2')
            b.box((x+dx*(.5*L+.87),y-D,2.08),(L-1.74,.5,.19),'tile')
        if rng.random()<.67:
            roof(x-side*3.48,y-D+1.33,5.89,2.82,2.36,.81,0,-1)
        if rng.random()<.84:
            grove(x+U(-2.55,2.55),y+U(-5.8,1.5),U(5.2,9.4),U(2.22,3.56))
        grove(x+L+1.,y+U(-7.,7.),U(5.45,12.1),U(2.65,4.45))
    # 分散巷子两边和院落角落的树群，远近相错，避免重复露出所有院墙。
    mats.update({k:mats['stone'] for k in ('white','brick','asphalt')})
    for j in range(-5,8):
        y=101.5+26.15*j
        drift=U(-1.,1.)
        for i in range(-10,11):
            if abs(i)<2 and j<0:continue
            x=26*i+(11. if i>=2 else -11. if i<=-2 else 0.)
            if abs(x)>269 or x*x+y*y>267**2:continue
            if rng.random()>.16:
                court(x+U(-.91,.91)+drift,y+U(-1.22,1.22))
            else:
                for m in range(6):
                    grove(x+U(-8,8),y+U(-9,9),U(7.5,15.),U(3.2,5.2))
            # 院外老树的冠幅临街，几处低洼位置形成更密的树线。
            if density.random()<.54:
                grove(x+density.uniform(-11.,10.),y-11.9,U(7.1,13.84),U(3.6,6.1))
    for s in (-1,1):
        for j in range(16):
            grove(s*U(52.,53.),-37.+j*7.8,U(5.8,9.75),U(2.4,3.7))
    for j in range(33):
        grove(j*6.4-103.,U(84.,89.),U(6.5,10.2),U(2.75,4.))
    # 在镇区北缘留下几道断续街面，打破山脚与屋脊之间笔直的交线。
    for j in range(66):
        a=-1.38+j*.042
        d=U(235,273)
        x=d*sin(a);y=d*cos(a)
        if rng.random()<.53 and x*x+y*y>250**2:
            flat(x,y,U(7.8,13.4),U(6.,11.))
        if rng.random()<.8:
            grove(x+U(-6,5),y-6,U(9.,16.),U(3.58,6.4))
    me=b.finish()[0].data
    # 寺外采用低对比的单色轻量材质。控制空气透视对灰瓦的提亮，避免泛白。
    palette={'stone':'B3A187','stone2':'797568','paving':'887960','dirt':'755F49',
        'tile':'292F31','tile2':'424544','ridge':'53514B','tree3':'233227',
        'tree':'3D4E31','tree2':'586037','grass':'545739','red':'63392C',
        'dark':'362A24','black':'212629','brick':'84614E','white':'BEBCAF','asphalt':'535354'}
    for index,key in enumerate(dict.fromkeys(b.keys)):
        mat=bpy.data.materials.new('远巷 · '+mats[key].name)
        mat.use_nodes=True;me.materials[index]=mat
        ns=mat.node_tree.nodes;link=mat.node_tree.links.new
        ns.clear()
        out=ns.new('ShaderNodeOutputMaterial');out.location=(953,100)
        surface=ns.new('ShaderNodeBsdfDiffuse');surface.location=(254,65)
        color=tuple((int(palette[key][k:k+2],16)/255.)**2.2 for k in (0,2,4))+(1.,)
        surface.inputs[0].default_value=color;mat.diffuse_color=color
        if key.startswith('tree') or key in ('tile','tile2','grass'):
            tex=ns.new('ShaderNodeTexCoord');tex.location=(-555,63)
            n=ns.new('ShaderNodeTexNoise');n.location=(-365,63)
            n.inputs['Scale'].default_value=3.5 if key.startswith('tree') else .96
            n.inputs['Detail'].default_value=2.8
            link(tex.outputs['Object'],n.inputs[0])
            ramp=ns.new('ShaderNodeValToRGB');ramp.location=(-125,63)
            for e,k,v in zip(ramp.color_ramp.elements,(.26,.73),(.21,1.24)):
                e.position=k;e.color=tuple(a*v for a in color[:3])+(1.,)
            link(n.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],surface.inputs[0])

        link(surface.outputs[0],out.inputs[0])
