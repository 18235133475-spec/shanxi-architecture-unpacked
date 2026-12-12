"""现场光、构件局部投影与材料。图像均为 CC0，来源见建模说明。"""
import bpy,zlib,math
from pathlib import Path
from mathutils import Vector
from random import Random
from finish import tree,rgb,ramp
import common as c
D=Path(__file__).resolve().parents[1]/'assets'
def grain(me,parts):
    # U 横纹，V 纵纹。每根杆从局部轴向投影，表面不跟世界坐标滑动。
    uv=me.uv_layers.new(name='锯面');buf=[0.]*(len(me.loops)*2)
    end=[0.]*len(me.polygons)
    rand=Random(zlib.crc32(me.name.encode()))
    for start,n,d,base,nv in parts:
        if d is None:
            a=me.vertices[base].co
            d=max((me.vertices[i].co-a for i in range(base,base+nv)),key=lambda v:v.length_squared)
            k=max(range(3),key=lambda i:abs(d[i]))
            d=[float(j==k) for j in range(3)]
        d=Vector(d).normalized()
        e=Vector((0,0,1)).cross(d).normalized() if abs(d.z)<.9999 else Vector((1,0,0))
        h=d.cross(e).normalized()
        a=rand.random();b=rand.random();w=rand.uniform(.89,1.28);l=rand.uniform(.54,.81)
        for j in range(start,start+n):
            f=me.polygons[j];normal=f.normal
            n1=abs(normal.dot(d))
            cut=n1>.88
            end[j]=min(1.,max(0.,(n1-.38)/.49))
            u=e if abs(normal.dot(h))>=abs(normal.dot(e)) or cut else h
            v=h if cut else d
            for i in f.loop_indices:
                p=me.vertices[me.loops[i].vertex_index].co
                buf[2*i]=u.dot(p)*w+a;buf[2*i+1]=v.dot(p)*(w if cut else l)+b
    uv.data.foreach_set('uv',buf)
    me.attributes.new('横断面','FLOAT','FACE').data.foreach_set('value',end)
def image(name):
    p=D/name
    im=bpy.data.images.load(str(p),check_existing=True)
    if '_disp_' in name or '_rough_' in name: im.colorspace_settings.name='Non-Color'
    return im
def replace(k):
    m=c.mats[k];t=m.node_tree;t.nodes.clear();N,L=tree(t)
    p=N('BsdfPrincipled',540,100);p.inputs['Specular IOR Level'].default_value=.29
    L(p.outputs[0],N('OutputMaterial',860,100).inputs[0])
    ob=N('TexCoord',-1890,-60);rand=N('ObjectInfo',-1920,360).outputs['Random']
    def link(i,x):
        if hasattr(x,'node'):L(x,i)
        else:i.default_value=x
    def vec(op,x,y,pos):
        z=N('VectorMath',*pos);z.operation=op;link(z.inputs[0],x);link(z.inputs[1],y)
        return z.outputs[0]
    def mix(op,x,y,f,pos):
        z=N('MixRGB',*pos);z.blend_type=op
        link(z.inputs[0],f);link(z.inputs[1],x);link(z.inputs[2],y);return z.outputs[0]
    def tex(name,co,pos,box=False):
        z=N('TexImage',*pos);z.image=image(name);L(co,z.inputs[0])
        if box:z.projection='BOX';z.projection_blend=.18
        return z.outputs[0]
    def scale(f,lo,hi,out1,out2,pos):
        z=N('MapRange',*pos);L(f,z.inputs[0])
        for i,v in enumerate((lo,hi,out1,out2)):z.inputs[i+1].default_value=v
        return z.outputs[0]
    def noise(co,scale,detail,pos):
        z=N('TexNoise',*pos,Scale=scale,Detail=detail,Roughness=.68);L(co,z.inputs[0]);return z.outputs[0]
    def bump(ht,d,s):
        z=N('Bump',240,-430,Strength=s,Distance=d)
        L(ht,z.inputs['Height']);L(z.outputs[0],p.inputs['Normal'])
    wood=k in ('red','wood','dark','light','close_wood','close_dark','close_light','black')
    close=k.startswith('close')
    rz=vec('MULTIPLY',rand,(.96,1.73,2.74),(-1590,375))
    loc=ob.outputs['Object']
    if wood:
        uv=vec('ADD',ob.outputs['UV'],rz,(-1360,240))
        if k=='red':
            uv=vec('MULTIPLY',uv,(1.14,.39,1.),(-1351,759))
        scan=tex('rough_wood_diff_2k.jpg',uv,(-1090,130))
        tone={'wood':(.94,.63,.51),'red':(.92,.224,.149),'dark':(.58,.42,.36),'light':(1.19,.92,.69),'black':(.12,.103,.096),
              'close_wood':(1.08,.76,.57),'close_dark':(.83,.57,.42),'close_light':(1.37,1.02,.76)}[k]
        tint=vec('MULTIPLY',scale(rand,0,1,.76,1.16,(-1150,530)),tone,(-852,495))
        ht=tex('rough_wood_disp_2k.jpg',uv,(-810,-440))
        face=N('Attribute',-840,803);face.attribute_name='横断面'
        if close:
            wave=N('TexWave',-820,1089,Scale=48,Distortion=7.8,Detail=4.5)
            wave.wave_type='RINGS';wave.rings_direction='X'
            origin=vec('ADD',loc,vec('MULTIPLY',rz,(.071,-.13,.092),(-1460,938)),(-1230,921))
            L(origin,wave.inputs[0])
            cut=tex('grey_plaster_02_diff_1k.jpg',vec('MULTIPLY',origin,(2,2,2),(-1320,1410)),(-887,1453),True)
            rings=mix('MULTIPLY',cut,wave.outputs[0],.27,(-570,1289))
            rings=vec('MULTIPLY',rings,scale(rand,0,1,.42,.68,(-435,1560)),(-220,1255))
            scan=mix('MIX',scan,rings,face.outputs['Fac'],(-350,787))
            ht=mix('MIX',ht,rings,face.outputs['Fac'],(-317,-458))
        if not close and k not in ('black','red'):
            rings=N('TexWave',-874,956,Scale=49,Distortion=11,Detail=6)
            rings.wave_type='RINGS';rings.rings_direction='Z';L(uv,rings.inputs[0])
            end=mix('MULTIPLY',scan,rings.outputs[0],.28,(-354,932))
            scan=mix('MIX',scan,end,face.outputs['Fac'],(-140,872))
        if k=='red':
            vecP=vec('ADD',loc,rz,(-1532,1378))
            patina=noise(vecP,2.86,6,(-827,988))
            scan=mix('MIX',scan,(.127,.115,.11,1.),scale(patina,.23,.66,.12,.57,(-427,1040)),(-185,1040))
            tint=mix('MIX',tint,(1.13,.89,.70,1.),scale(patina,.52,.715,.0,.77,(-370,744)),(-156,618))
        color=vec('MULTIPLY',scan,tint,(-82,248))
        if close:
            occ=N('AmbientOcclusion',-412,1961,Distance=.072);occ.samples=3;occ.only_local=False
            color=mix('MULTIPLY',color,occ.outputs[0],.72,(277,531))
        rough=tex('rough_wood_rough_2k.jpg',uv,(-1070,-835)) if close else scan
        L(scale(rough,0,1,.52,.91,(17,-230)),p.inputs['Roughness'])
        bump(ht,.0048 if close else .0032 if k=='red' else .007,.53)
    else:
        path,tone,sc={
        'tile':('grey_plaster_02',(.28,.32,.38),1.6),'tile2':('grey_plaster_02',(.41,.45,.52),1.6),
        'ridge':('grey_plaster_02',(.42,.46,.49),1.9),'stone':('grey_plaster_02',(1.53,1.53,1.56),.54),
        'stone2':('concrete_floor_worn_02',(1.21,1.28,1.46),.72),'paving':('concrete_floor_worn_02',(1.6,1.65,1.78),.32),
        'plaster':('plaster_grey_04',(1.66,1.70,1.70),.32),'bronze':('grey_plaster_02',(.33,.32,.29),3.5)}[k]
        coord=vec('ADD',loc,rz,(-1320,195)); v=vec('MULTIPLY',coord,(sc,sc,sc),(-1090,211))
        if k in ('stone','stone2','paving'):
            coord=vec('ADD',coord,vec('MULTIPLY',N('ObjectInfo',-1630,821).outputs['Random'],(1.2,2.7,1.9),(-1230,873)),(-1060,815))
            attr=N('Attribute',-1321,-275);attr.attribute_name='石材取样'
            extra=vec('MULTIPLY',attr.outputs['Fac'],(7.23,3.52,6.87),(-1130,-252))
            v=vec('ADD',v,extra,(-960,-158))
        scan=tex(path+'_diff_1k.jpg',v,(-765,219),True)
        vari=noise(coord,.81,5,(-898,660))
        tint=vec('MULTIPLY',scale(vari,.23,.74,.56,1.44,(-576,648)),tone,(-327,590))
        color=vec('MULTIPLY',scan,tint,(-58,260))
        if k=='paving':
            attr=N('Attribute',-185,1030);attr.attribute_name='石材取样'
            color=vec('MULTIPLY',color,scale(attr.outputs['Fac'],0,1,.68,1.24,(80,1008)),(277,718))
        if k=='bronze':
            p.inputs['Metallic'].default_value=.67
            color=mix('MIX',color,(.024,.059,.055,1),scale(noise(coord,7.15,7,(-716,1028)),.57,.7,0,.96,(-470,923)),(181,709))
        p.inputs['Roughness'].default_value=.58 if k=='bronze' else .82
        bump(scan,.026 if k in ('stone','stone2','paving') else .005,.54)
    L(color,p.inputs['Base Color'])
def sky(sc):
    w=sc.world;t=w.node_tree;t.nodes.clear();N,L=tree(t)
    rot=N('Mapping',-829,231);rot.inputs['Rotation'].default_value[2]=-.92
    L(N('TexCoord',-1119,212).outputs['Generated'],rot.inputs[0])
    env=N('TexEnvironment',-560,233);env.image=image('kiara_2_sunrise_4k.hdr')
    L(rot.outputs[0],env.inputs[0])
    cap=N('VectorMath',-172,233);cap.operation='MINIMUM';cap.inputs[1].default_value=(6.,6.,6.)
    L(env.outputs[0],cap.inputs[0])
    bg=N('Background',162,228,Strength=1.14);L(cap.outputs[0],bg.inputs[0]);L(bg.outputs[0],N('OutputWorld',421,233).inputs[0])
    for o in list(sc.objects):
        if o.type!='LIGHT':continue
        if '日照' not in o.name:bpy.data.objects.remove(o,do_unlink=True);continue
        o.location=(59,-27,22);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.energy=4.2;o.data.angle=.076;o.data.color=(1.,.815,.641)
    lamp=bpy.data.lights.new('侧窗散射','AREA');lamp.shape='RECTANGLE';lamp.size=2.1;lamp.size_y=1.32
    l=c.ob('斜撑侧窗散光',lamp,c.cols['stage']);l.location=(1.4,-9.34,41.43)
    l.rotation_euler=Vector((.33,1,-.24)).to_track_quat('-Z','Y').to_euler();lamp.color=(.91,.897,.78)
    for f,a in [(190,0.),(191,44.),(240,44.),(241,0.)]:
        lamp.energy=a;lamp.keyframe_insert(data_path='energy',frame=f)
def apply(sc):
    for ob,delta in c.hero_parts:
        me=ob.data;grain(me,[(0,len(me.polygons),(1,0,0),0,len(me.vertices))])
    for me in list(bpy.data.meshes):
        if any(m in (c.mats[k] for k in ['stone','stone2','paving']) for m in me.materials):
            r=Random(zlib.crc32(me.name.encode()))
            seq=[r.random() for i in range(len(me.polygons)//6+1)]
            me.attributes.new('石材取样','FLOAT','FACE').data.foreach_set('value',[seq[p.index//6] for p in me.polygons])
        if not me.uv_layers and any(m in (c.mats[k] for k in ['wood','light','dark','red','black']) for m in me.materials):
            grain(me,[(0,len(me.polygons),(.924,.383,0) if '角梁' in me.name else (1,0,0),0,len(me.vertices))])
    for k in ('red','dark','light','wood','black','close_wood','close_dark','close_light','plaster','tile','tile2','ridge','bronze','stone','stone2','paving'):replace(k)
    for o in sc.objects:
        if not o.type=='MESH' or o.get('屋面序')!=0 or not any(k in o.name for k in ('角梁','方头飞椽','檐口木','飞子')):continue
        b=o.modifiers.new('缘口钝化','BEVEL');b.width=.0091;b.segments=2;b.limit_method='ANGLE';b.harden_normals=True;b.angle_limit=.52
    sky(sc)
    import air
    air.air(sc);air.bounce(sc)
def settings(sc,w,n):
    import stage
    stage.settings(sc,w,min(16,n));sc.render.engine='CYCLES'
    y=sc.cycles;y.device='GPU';y.samples=n;y.use_denoising=True;y.max_bounces=3;y.diffuse_bounces=2;y.glossy_bounces=1;y.use_adaptive_sampling=False
    y.use_animated_seed=False;y.sample_clamp_indirect=3.;y.caustics_reflective=False;y.caustics_refractive=False
    sc.render.use_persistent_data=True
    sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.41
