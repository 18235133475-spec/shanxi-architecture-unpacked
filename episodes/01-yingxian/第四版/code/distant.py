"""佛宫寺远景。连续山地为无测绘指向的视觉衬景，不对应具体山峰。
主景在原点、正北为 +Y。东南晨光照坡，近谷积霭，远处与天空逐渐合色。
地形、坡向与初始空气透视在装配时计算，镜头运动时保留真实视差。
"""
import numpy as np


def _terrain():
    # 角向无缝回环。接地边缘埋入环境地坪，最远处落在镜头的远裁剪面内。
    n,rows=2176,36
    rng=np.random.default_rng(10156)
    a=np.arange(n)[None,:]/n
    u=np.arange(rows+1)[:,None]
    def field(ang,bands,radial=0.,v=0.):
        """按圆周首尾相接的二维网格插值，径向可指定山谷弯折。"""
        x=ang*bands
        y=np.asarray(v)*radial
        i=np.floor(x).astype(int);j=np.floor(y).astype(int)
        fx=x-i;fy=y-j
        fx=fx*fx*(3.-2.*fx);fy=fy*fy*(3.-2.*fy)
        j=j-j.min()
        values=rng.uniform(-1.,1.,(int(j.max())+2,bands))
        def sample(t):
            return values[t,i%bands]*(1.-fx)+values[t,(i+1)%bands]*fx
        return sample(j)*(1.-fy)+sample(j+1)*fy

    # 坡脚、山肩、主脊与岔沟连为同一片网格。各脊在平面上错开，
    # 使较近的山嘴能盖住后排峰顶，视线也能沿缺口向纵深延伸。
    r=261.+15.1*u+3.3*field(a,18,.29,u)
    theta=(2.*np.pi)*a+.006*(u-25.)+.024*field(a,7,.19,u)
    x=r*np.sin(theta);y=r*np.cos(theta)
    folds=a+.012*field(a,14,.29,u)+.003*field(a,43,.47,u)
    branch=field(folds,66,.14,u)
    gully=field(folds,153,.27,u)
    grit=field(a,399,.56,u)
    z=.131*u
    for peak,width,h in [(3.8,2.17,10.8),(9.6,2.74,21.),(15.3,3.08,29.),
                         (22.7,3.90,38.2),(31.2,4.55,55.)]:
        pos=peak+field(a,11)*1.94+field(a,28)*.74+field(a,81)*.42
        offset=(u-pos)/(width*(1+.19*field(a,17)))
        mass=(1.+.46*field(a,9)+.22*field(a,28)+.103*field(a,85))
        profile=np.exp(-np.abs(offset)**1.48)
        z=z+h*mass*profile
    z*=1.+.102*branch-.096*np.abs(gully)+.035*grit+.024*field(a,926,.67,u)
    z+=.47*field(a,1315,.86,u)
    z[0,:]=-1.6
    z[-1,:]=.0

    # 根据地形本身的坡向计算阴面和朝向日光的山坡。微小折面不单独描边。
    pts=np.stack((x,y,z),axis=-1)
    along=np.roll(pts,-1,axis=1)-np.roll(pts,1,axis=1)
    across=np.gradient(pts,axis=0)
    normal=np.cross(along,across)
    normal/=np.maximum(np.linalg.norm(normal,axis=-1,keepdims=True),1.e-9)
    sun=np.array([.76,-.66,.42]);sun/=np.linalg.norm(sun)
    light=np.clip((normal @ sun)*1.37-.13,0.,1.)
    light=(.58*light+.21*np.roll(light,1,axis=1)+.21*np.roll(light,-1,axis=1))
    clouds=field(a,17,.092,u)
    light*=np.clip(.75+.39*clouds,.32,1.)
    green=np.array([.026,.049,.057]);ochre=np.array([.194,.157,.113])
    earth=green+(ochre-green)*light[:,:,None]
    earth*=1.+(.15*branch+.083*grit+.06*gully)[:,:,None]

    # 谷底中的低空水汽局部增亮。山脊由近及远渐失饱和度，压低天际线反差。
    distance=np.clip((r-264.)/490.,0.,1.)
    morning=np.clip(.5+.5*(.755*np.sin(theta)-.656*np.cos(theta)),0.,1.)**2
    cool=np.array([.527,.633,.673]);warm=np.array([.899,.684,.445])
    sky=cool+(warm-cool)*morning[:,:,None]
    valley=np.exp(-np.maximum(0.,z)/(7.2+.018*r))
    fog=.156+.594*distance+.062*distance**3
    fog+=.18*valley*(1.-distance)+.035*clouds+.024*branch
    fog=np.clip(fog,.156,.87)
    colors=earth*(1.-fog[:,:,None])+sky*fog[:,:,None]
    rgba=np.ones((rows+1,n,4),dtype=np.float32)
    rgba[:,:,:3]=colors
    # 相邻面共享顶点，朝向为上半球。
    idx=np.arange(n*rows).reshape(rows,n)
    q=np.roll(idx,-1,axis=1)
    faces=np.stack([idx,q,q+n,idx+n],axis=-1).reshape(-1,4)
    return pts.reshape(-1,3),faces,rgba.reshape(-1,4)


def mountains():
    import bpy
    from common import mats,cols,groups,ob
    v,f,color=_terrain()
    me=bpy.data.meshes.new('晨山 · 起伏坡地')
    me.from_pydata(v.tolist(),[],f.tolist());me.update()
    attr=me.color_attributes.new(name='SlopeTone',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',color.ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(f))
    o=ob('远山 · 向阳坡与谷地',me,cols['site'],groups['site'])
    o.visible_shadow=False
    o['场景范围']='远处山地与植被均为衬景，非实测地形。'
    mat=mats['mount0']=bpy.data.materials.new('远山 · 晨光与空气透视')
    mat.diffuse_color=(.31,.395,.46,1.)
    mat.use_nodes=True
    me.materials.append(mat)
    nt=mat.node_tree;nt.nodes.clear()
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    link=nt.links.new
    tint=node('VertexColor',-610,230);tint.layer_name='SlopeTone'
    tc=node('TexCoord',-1040,-50)
    noise=node('TexNoise',-840,-50)
    noise.inputs['Scale'].default_value=.17
    noise.inputs['Detail'].default_value=4.1
    noise.inputs['Roughness'].default_value=.64
    link(tc.outputs['Object'],noise.inputs['Vector'])
    variation=node('MapRange',-608,-40)
    for i,k in enumerate((.24,.76,.924,1.068)):variation.inputs[i+1].default_value=k
    link(noise.outputs['Fac'],variation.inputs[0])
    soil=node('MixRGB',-323,215);soil.blend_type='MULTIPLY'
    soil.inputs[0].default_value=1.
    link(tint.outputs['Color'],soil.inputs[1]);link(variation.outputs[0],soil.inputs[2])
    cam=node('CameraData',-580,-304)
    aerial=node('MapRange',-321,-251)
    for i,k in enumerate((288.,921.,.0,.19)):aerial.inputs[i+1].default_value=k
    link(cam.outputs['View Distance'],aerial.inputs[0])
    air=node('MixRGB',-66,176);air.inputs[2].default_value=(.625,.679,.703,1.)
    link(aerial.outputs[0],air.inputs[0]);link(soil.outputs[0],air.inputs[1])
    em=node('Emission',177,153);link(air.outputs[0],em.inputs['Color'])
    out=node('OutputMaterial',393,153);link(em.outputs[0],out.inputs['Surface'])
    return o
