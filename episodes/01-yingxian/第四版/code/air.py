import bpy,math
from mathutils import Vector
from finish import tree
import common as c
HAZE=(.461,.528,.604,1.)
def air(sc):
    # 极远处的天空和地物共用一条灰蓝色的消隐带。仅作用于直接视线。
    t=sc.world.node_tree;N,L=tree(t)
    coord=next(n for n in t.nodes if n.type=='TEX_COORD').outputs['Generated']
    xyz=N('SeparateXYZ',-1060,-380);L(coord,xyz.inputs[0])
    map=N('Mapping',-830,-156);map.inputs['Rotation'].default_value[2]=-.92;map.inputs['Scale'].default_value[2]=1.85
    map.inputs['Location'].default_value[2]=.029;L(coord,map.inputs[0])
    tex=N('TexEnvironment',-612,-150);tex.image=next(n for n in t.nodes if n.type=='TEX_ENVIRONMENT' and n.image).image;L(map.outputs[0],tex.inputs[0])
    sky=N('MixRGB',-348,-41);sky.inputs[2].default_value=HAZE;L(tex.outputs[0],sky.inputs[1])
    sky.inputs[0].default_value=.39
    mr=N('MapRange',-819,-667);mr.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate((-.01,.074,0.,1.)):mr.inputs[i+1].default_value=v
    L(xyz.outputs[2],mr.inputs[0])
    fade=N('MixRGB',-142,-156);fade.inputs[1].default_value=HAZE;L(sky.outputs[0],fade.inputs[2]);L(mr.outputs[0],fade.inputs[0])
    mr2=N('MapRange',-130,-618);mr2.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate((.02,.19,0.,1.)):mr2.inputs[i+1].default_value=v
    L(xyz.outputs[2],mr2.inputs[0])
    skyfull=N('MixRGB',89,-245);L(fade.outputs[0],skyfull.inputs[1]);L(tex.outputs[0],skyfull.inputs[2]);L(mr2.outputs[0],skyfull.inputs[0])
    head=N('Background',353,-123,Strength=1.);L(skyfull.outputs[0],head.inputs[0])
    mix=N('MixShader',600,50);L(N('LightPath',297,-468).outputs[0],mix.inputs[0])
    out=next(n for n in t.nodes if n.type=='OUTPUT_WORLD');out.location=(849,177);L(out.inputs[0].links[0].from_socket,mix.inputs[1]);L(head.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs[0])
    for mat in set(m for me in bpy.data.meshes for m in me.materials if m and m.use_nodes):
        t=mat.node_tree;N,L=tree(t)
        out=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if not out or not out.inputs[0].is_linked:continue
        mat.cycles.emission_sampling='NONE'
        f=out.inputs[0].links[0].from_socket
        out.location=(1660,286)
        v=N('VectorMath',170,1460);v.operation='MULTIPLY';v.inputs[1].default_value=(1.,1.,0.)
        L(N('NewGeometry',-158,1412).outputs[0],v.inputs[0]);dist=N('VectorMath',428,1353);dist.operation='LENGTH';L(v.outputs[0],dist.inputs[0])
        mr=N('MapRange',658,1300);mr.interpolation_type='SMOOTHSTEP'
        for i,a in enumerate((75.,330.,0.,1.)):mr.inputs[i+1].default_value=a
        L(dist.outputs[1],mr.inputs[0])
        k=N('Math',938,1165);k.operation='MULTIPLY';L(mr.outputs[0],k.inputs[0]);L(N('LightPath',665,896).outputs[0],k.inputs[1])
        e=N('Emission',1051,585,Color=HAZE,Strength=1.)
        blend=N('MixShader',1354,286);L(k.outputs[0],blend.inputs[0]);L(f,blend.inputs[1]);L(e.outputs[0],blend.inputs[2]);L(blend.outputs[0],out.inputs[0])
def bounce(sc):
    def card(name,xyz,at,size,power,col,span=None):
        l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.size=size;l.color=col
        o=c.ob(name,l,c.cols['stage']);o.location=xyz;o.rotation_euler=(Vector(at)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        l.energy=power
        if span:
            a,b=span
            for f,e in [(a-1,0.),(a,power),(b,power),(b+1,0.)]:
                l.energy=e;l.keyframe_insert(data_path='energy',frame=f)
    card('庭前反射',(1,-25,4.03),(0,-13,7.26),13.,765,(.86,.90,1.))
    card('暗层后槽天光',(1.16,-7.09,41.36),(5.31,-6.6,40.87),2.38,33,(.70,.83,1.),(191,240))
    card('暗层内槽墙面漫射',(4.26,-4.31,41.1),(3.6,-7.44,41.1),1.8,18,(1.,.83,.68),(191,240))
    card('窗沿散射',(1.2,-8.73,41.1),(1.86,-9.81,41.35),1.34,4.5,(.86,.85,1.),(191,240))
    card('卯孔漫反射',(-.04,-20.1,94.5),(1.82,-19.,91.),3.5,128,(.90,.96,1.),(241,316))
