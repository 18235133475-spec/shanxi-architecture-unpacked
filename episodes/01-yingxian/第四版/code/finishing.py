"""刨切面局部年轮、角部磨钝、底板反光。所有改动都是外观近似。"""
import bpy,common as c,math
from mathutils import Vector
from math import sin,cos
from patina import Surface
def add():
    # 横梁和柱脚各用独立的偏移和轴向采样，近摄木节不镜像。
    for o in c.cols['A5'].objects:
        if o.type!='MESH' or not o.name.endswith('南'):continue
        if '柱脚环枋' in o.name or '平坐内外槽' in o.name or '平坐承挑' in o.name:
            o.data=o.data.copy()
            if o.data.uv_layers.active:
                for uv in o.data.uv_layers.active.data:
                    x,y=uv.uv
                    uv.uv=(x*.91+.262+.041*sin(y*2.),y*.44+.032*sin(y*2.)+.153)
            if not any(m.type=='BEVEL' for m in o.modifiers):
                m=o.modifiers.new('木面钝化','BEVEL');m.width=.0062;m.segments=3;m.harden_normals=True
        if '柱脚环枋' in o.name:
            m=o.modifiers.new('起伏','SUBSURF');m.subdivision_type='SIMPLE';m.levels=0;m.render_levels=3
            t=bpy.data.textures.new('干裂质感','CLOUDS');t.noise_scale=.043;t.noise_depth=3
            m=o.modifiers.new('旧痕','DISPLACE');m.texture=t;m.strength=.0054
    for i,(ob,_) in enumerate(c.hero_parts):
        if ob['部类']!='斗' or i==0:continue
        # 断面有各自木色，避开一字排开的小斗同光同色。
        ob.data.materials[0]=c.mats['close_wood' if i%5 in (2,3) else 'close_dark']
        for mod in ob.modifiers:
            if mod.type=='BEVEL':
                mod.width*=1+.49*sin(i*2.1)
                mod.angle_limit=.44
            if mod.type=='SUBSURF':
                mod.subdivision_type='CATMULL_CLARK';mod.render_levels=2;mod.levels=0
            if mod.type=='DISPLACE':mod.strength=.0083
        for v in ob.data.vertices:
            x,y,z=v.co
            v.co.x+=.0038*sin(34*y+3.1*i)*sin(6.3+22*z)
            v.co.y+=.0032*sin(29*x+7*i)*sin(1+15*z)
    # 用沿杆材方向的椭圆等径线给树心偏移和缺年轮，年轮汇入原横截面。
    for k in ('close_dark','close_wood','close_light'):
        m=c.mats[k];a=Surface(m)
        end=a.node('Attribute');end.attribute_name='横断面'
        ran=a.node('ObjectInfo').outputs['Random']
        off=a.node('CombineXYZ')
        a.L(a.map(ran,0,1,-.38,.456),off.inputs[1])
        a.L(a.map(ran,0,1,-.24,.367),off.inputs[2])
        v=a.node('VectorMath');v.operation='ADD';a.L(a.pos,v.inputs[0]);a.L(off.outputs[0],v.inputs[1])
        v2=a.node('VectorMath');v2.operation='MULTIPLY';a.L(v.outputs[0],v2.inputs[0]);v2.inputs[1].default_value=(0.,1.,.87)
        r=a.node('VectorMath');r.operation='LENGTH';a.L(v2.outputs[0],r.inputs[0])
        n=a.noise(v.outputs[0],16.,3.4)
        dist=a.math('ADD',r.outputs[1],a.map(n,.25,.76,-.009,.009))
        waves=a.math('SINE',a.math('MULTIPLY',dist,a.map(ran,0.,1.,349.,659.)))
        rings=a.map(waves,-.8,.45,.882,1.076)
        tex=a.mix(end.outputs['Fac'],a.original,rings,'MULTIPLY')
        temper=a.map(n,.28,.68,.08,.84)
        mild=a.mix(temper,a.original,tex)
        a.L(mild,a.base)
        a.bump(a.math('MULTIPLY',end.outputs['Fac'],waves),.00035,.21)
    # 只给上层瓦沟做含尘和积垢差异，保持檐铃近景与朱漆色一致。
    toned={}
    for i in range(1,6):
        for ob in c.cols['R'+str(i)].objects:
            if not ob.name.startswith('檐%d.南｜灰瓦'%i):continue
            for q,m in enumerate(ob.data.materials):
                if m not in (c.mats['tile'],c.mats['tile2']):continue
                if m not in toned:
                    slab=m.copy();slab.name=m.name+' · 老瓦沟'
                    a=Surface(slab)
                    al=a.node('Attribute');al.attribute_name='瓦沟积垢'
                    deep=a.map(al.outputs['Fac'],.0,.97,.92,.27)
                    mix=a.mix(1.,a.original,deep,'MULTIPLY')
                    a.L(mix,a.base)
                    toned[m]=slab
                ob.data.materials[q]=toned[m]
    # 斜落的太阳把亮面反射到木塔下面，防止仰拍分层成为纯黑的平片。
    lamp=bpy.data.lights.new('庭院散射回填','AREA');lamp.shape='DISK';lamp.size=52;lamp.color=(1.,.841,.675)
    o=c.ob('庭院散射回填',lamp,c.cols['stage']);o.location=(27,-7,15)
    o.rotation_euler=Vector((-.44,.1,1)).to_track_quat('-Z','Y').to_euler()
    for f,e in [(1,0),(98,0),(200,5600),(312,5600),(313,0),(672,0),(673,5600),(694,5600),(750,0),(768,0)]:
        lamp.energy=e;lamp.keyframe_insert(data_path='energy',frame=f)

    from sequence import lift,clock
    for i in range(2,6):
        lamp=bpy.data.lights.new('铺板下漫射 · '+str(i),'AREA')
        lamp.shape='DISK';lamp.size=16.;lamp.color=(.95,.855,.745)
        o=c.ob('铺板下漫射 · '+str(i),lamp,c.cols['stage'],c.groups['F'+str(i)])
        o.location=(2.8,-.2,c.levels[i]['z0']-3.05)
        o.rotation_euler=(math.pi,0,0)
        # 只在层间有足够距离时照亮底面。
        for f,e in [(1,0),(147,0),(199,410),(312,410),(313,0),(672,0),(673,410),(692,410),(732,0),(768,0)]:
            lamp.energy=e;lamp.keyframe_insert(data_path='energy',frame=f)
