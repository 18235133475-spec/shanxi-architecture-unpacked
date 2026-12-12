"""材质与日光。所有纹理使用对象坐标，网格拆分时纹理随物体移动。"""
from common import *
from math import radians
def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
def tree(t):
    def N(kind,x,y,**inputs):
        node=t.nodes.new("ShaderNode"+kind)
        node.location=(x,y)
        for i,v in inputs.items():
            node.inputs[i].default_value=v
        return node
    return N,t.links.new
def ramp(node,palette):
    el=node.color_ramp.elements
    for i,(position,color) in enumerate(palette):
        p=el[i] if i<2 else el.new(position)
        p.position=position;p.color=rgb(color) if isinstance(color,str) else color
    return node
def texture(key,name,low,high,axis,rough,metal=0.,bump=.004):
    m=bpy.data.materials.new(name);m.use_nodes=True
    mats[key]=m
    t=m.node_tree; t.nodes.clear()
    N,L=tree(t)
    ob=N('TexCoord',-1110,0)
    pos=N('VectorMath',-910,0);pos.operation='MULTIPLY'; pos.inputs[1].default_value=axis
    L(ob.outputs['Object'],pos.inputs[0])
    macro=N('TexNoise',-680,-160,Scale=1.3,Detail=4.2,Roughness=.68,Distortion=.29)
    grain=N('TexNoise',-680,160,Scale=6.1,Detail=3.3,Roughness=.61,Distortion=.58)
    L(pos.outputs[0],macro.inputs[0]);L(pos.outputs[0],grain.inputs[0])
    mix=N('MixRGB',-390,45);mix.inputs[0].default_value=.51
    L(macro.outputs[0],mix.inputs[1]);L(grain.outputs[0],mix.inputs[2])
    col=ramp(N('ValToRGB',-150,70),[(.325,low),(.68,high)])
    L(mix.outputs[0],col.inputs[0])
    p=N('BsdfPrincipled',220,60,Roughness=rough,Metallic=metal)
    p.inputs['Specular IOR Level'].default_value=.26
    L(col.outputs[0],p.inputs['Base Color'])
    if key in ('wood','dark','light','red','paint','black'):
        ao=N('AmbientOcclusion',-92,365,Distance=1.15);ao.samples=12
        L(col.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p.inputs['Base Color'])
    if key in ('wood','dark','red','light') or key.startswith('close_'):
        # 细长分岔的纤维缝。拉长局部纵轴的噪声等值线，避免规则平行条。
        vein=N('VectorMath',-1060,-540);vein.operation='MULTIPLY'
        vein.inputs[1].default_value=(12,12,.30) if key=='red' else (.29,9,12)
        L(ob.outputs['Object'],vein.inputs[0])
        fiss=N('TexNoise',-838,-562,Scale=1.26,Detail=3.,Roughness=.56,Distortion=.23)
        L(vein.outputs[0],fiss.inputs[0])
        crack=ramp(N('ValToRGB',-572,-560),[(.335,'FFFFFF'),(.365,'605349'),(.373,'463526'),(.396,'FFFFFF')])
        L(fiss.outputs[0],crack.inputs[0])
        aged=N('MixRGB',-149,-553);aged.blend_type='MULTIPLY';aged.inputs[0].default_value=.76 if key.startswith('close_') else .51
        L(p.inputs['Base Color'].links[0].from_socket,aged.inputs[1]);L(crack.outputs[0],aged.inputs[2])
        L(aged.outputs[0],p.inputs['Base Color'])
    if bump:
        b=N('Bump',-50,-240,Strength=.34,Distance=bump)
        L(grain.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    out=N('OutputMaterial',500,60);L(p.outputs[0],out.inputs[0])
    m.diffuse_color=tuple((a+b)/2 for a,b in zip(rgb(low),rgb(high)))
    return m
def palette():
    x=(1.5,13,13);z=(11,11,1.6);rock=(2,2,2)
    for key,name,c1,c2,direction in [
        ('wood','松木 · 老蜜褐','3B2C26','93725A',x),
        ('dark','老榫 · 乌褐','281D1B','876346',x),
        ('light','木栓 · 浅褐','69442C','B68554',x),
        ('red','朱髹 · 斑驳柱身','41211A','7E4333',z),
        ('paint','彩画 · 褪青','25393C','79918A',x),
        ('black','漆底 · 乌黑','130F0E','3A2A23',x),
        ('plaster','灰泥 · 暖白','AD9D86','F6E8CD',rock),
        ('tile','筒瓦 · 苍灰','292A2C','505350',(1,1,2)),
        ('tile2','砖瓦 · 石墨','34383B','63635F',rock),
        ('ridge','垂脊 · 瓦灰','3A3937','70685D',rock),
        ('stone','台明 · 浅石','857A68','DECFB7',rock),
        ('stone2','条石 · 灰青','625F5D','B9B4A5',rock),
        ('paving','地坪 · 灰褐','706D65','B5AB9E',(1,1,1)),
        ('grass','树池 · 草木','47482D','827D50',rock),
        ('tree','松柏 · 墨绿','16261B','506039',(3,3,5)),
        ('tree2','槐 · 叶尖','364129','8C8C50',(3,3,5)),
        ('tree3','柏 · 阴面','0D1713','334531',(3,3,5)),
        ('dirt','黄土 · 壤','604637','A78B64',rock),
        ('bronze','风铎 · 熟铜','251E19','826F4B',rock),
        ('gold','销金线','7F5429','D3AB62',rock),
    ]:
        metal=key in ('bronze','gold')
        texture(key,name,c1,c2,direction,.56 if metal else .78,.59 if metal else 0,.008 if key in ('stone2','stone','tree') else .003)
    for key,low,high in [('wood','30241D','99785D'),('dark','231C18','73513E'),('light','614433','D8AD7F')]:
        m=texture('close_'+key,'近景 · '+key,low,high,(1.63,22.,24.),.76,0,.0025)
        t=m.node_tree;N,L=tree(t)
        p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        existing=p.inputs['Base Color'].links[0].from_socket
        co=next(n for n in t.nodes if n.type=='TEX_COORD')
        vec=N('VectorMath',-970,530);vec.operation='MULTIPLY';vec.inputs[1].default_value=(.058,1,1.1);L(co.outputs['Object'],vec.inputs[0])
        wave=N('TexWave',-680,530,Scale=16,Distortion=6,Detail=3)
        wave.wave_type='RINGS';wave.rings_direction='X'
        L(vec.outputs[0],wave.inputs[0])
        line=ramp(N('ValToRGB',-415,465),[(.16,'A98967'),(.45,'FFFFFF')])
        L(wave.outputs[0],line.inputs[0])
        mix=N('MixRGB',-90,405);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.225
        L(existing,mix.inputs[1]);L(line.outputs[0],mix.inputs[2]);L(mix.outputs[0],p.inputs['Base Color'])
        ao=N('AmbientOcclusion',-75,680,Distance=.34);ao.samples=12
        L(mix.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p.inputs['Base Color'])
def lighting(sc):
    w=bpy.data.worlds.new('天光｜塞上 · 晨光');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear()
    N,L=tree(t)
    tc=N('TexCoord',-1200,30)
    split=N('SeparateXYZ',-935,190);L(tc.outputs['Normal'],split.inputs[0])
    d=N('MapRange',-725,220)
    for i,v in enumerate((-.055,.67,0,1)): d.inputs[i+1].default_value=v
    inv=N('Math',-930,10);inv.operation='MULTIPLY';inv.inputs[1].default_value=-1
    L(split.outputs[2],inv.inputs[0]);L(inv.outputs[0],d.inputs[0])
    sky=ramp(N('ValToRGB',-475,210),[(.0,'F6D7AC'),(.18,'CBD5D0'),(.51,'7295A8'),(1.,'385F7D')])
    L(d.outputs[0],sky.inputs[0])
    noise=N('TexNoise',-720,-250,Scale=3.3,Detail=6.8,Roughness=.58,Distortion=.43)
    a=N('VectorMath',-955,-235);a.operation='MULTIPLY';a.inputs[1].default_value=(.85,1.47,4.36)
    L(tc.outputs['Normal'],a.inputs[0]);L(a.outputs[0],noise.inputs[0])
    clouds=N('MapRange',-445,-230)
    for i,v in enumerate((.511,.713,0,.83)):clouds.inputs[1+i].default_value=v
    L(noise.outputs[0],clouds.inputs[0])
    mix=N('MixRGB',-112,145);mix.inputs[2].default_value=rgb('FFEBD0')
    L(clouds.outputs[0],mix.inputs[0]);L(sky.outputs[0],mix.inputs[1])
    east=N('MapRange',-305,-511)
    for i,v in enumerate((-.66,.62,.37,0.)):east.inputs[i+1].default_value=v
    L(split.outputs[0],east.inputs[0])
    tint=N('MixRGB',113,-250);tint.blend_type='ADD'
    tint.inputs[2].default_value=rgb('EBA864')
    L(east.outputs[0],tint.inputs[0]);L(mix.outputs[0],tint.inputs[1])
    bg=N('Background',358,140,Strength=1.22);L(tint.outputs[0],bg.inputs[0])
    rays=N('LightPath',-150,-330)
    strength=N('MapRange',100,-140);strength.inputs[3].default_value=.535;strength.inputs[4].default_value=1.27
    L(rays.outputs[0],strength.inputs[0]);L(strength.outputs[0],bg.inputs[1])
    out=N('OutputWorld',425,140);L(bg.outputs[0],out.inputs[0])
    def sun(name,position,energy,tint,angle,shadows=True):
        data=bpy.data.lights.new(name,'SUN');data.energy=energy;data.color=tint;data.angle=radians(angle)
        data.use_shadow=shadows
        o=ob(name,data,cols['stage']);o.location=position
        o.rotation_euler=(-Vector(position)).to_track_quat('-Z','Y').to_euler()
    sun('日照 · 东南',(51,-41,30),5.4,(1.,.835,.65),2.5)
    sun('天幕反射',(-31,-12,28),.48,(.68,.82,1.),25,False)
    sun('庭院反射',(-2,-10,-22),.32,(1.,.91,.78),32,False)
def mountains():
    # 场景远界用起伏的山脊压住地平线，仅作空间示意。
    for j,(dist,base,c1,c2) in enumerate(((415.,31.,'9EABAD','D3C8B4'),(354.,19.,'84949A','C2BAA9'),(309.,10.,'6F8281','A8AB96'))):
        k='mount'+str(j)
        m=mats[k]=bpy.data.materials.new('远山 · '+str(3-j));m.use_nodes=True
        t=m.node_tree;t.nodes.clear();N,L=tree(t)
        co=N('TexCoord',-720,0)
        sep=N('SeparateXYZ',-530,0);L(co.outputs['Generated'],sep.inputs[0])
        c=ramp(N('ValToRGB',-325,0),[(.28,c2),(.89,c1)]);L(sep.outputs[2],c.inputs[0])
        e=N('Emission',-40,0);L(c.outputs[0],e.inputs[0])
        out=N('OutputMaterial',175,0);L(e.outputs[0],out.inputs[0])
        b=Batch('山影 '+str(j),'site');v=[];f=[]
        for i in range(3073):
            a=i*2*pi/3072.;p=a+j
            h=base*(.93+sum(w*cos(n*p+1.86*n) for n,w in [(5,.21),(17,.105),(35,.074),(73,.045),(142,.022),(260,.018),(357,.012),(703,.011),(1198,.008)]))
            v.extend([(dist*sin(a),dist*cos(a),z) for z in (-5.,h)])
            if i:f.append((i*2-2,i*2-1,i*2+1,i*2))
        b.mesh(v,f,k)
        for o in b.finish():o.visible_shadow=False
