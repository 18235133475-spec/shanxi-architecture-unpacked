from math import *
import luthier,bpy,stage,common as c,shots as s,timber,patina
from mathutils import Vector
from sequence import clock,rig,ease,lift
def pick(f):
    v=clock(f)
    if 313<=f<=420:
        t=(f-313)/107
        return timber.view(t),2.55,timber.focus(t)
    if 421<=f<=504:
        return patina.view((f-421)/83),2.5,None
    if 505<=f<=672:return luthier.macro(v,f)
    return rig(f,lift('R5',v)),6.,None
def remap(id,fun):
    if not id.animation_data:return
    for fc in id.animation_data.action.fcurves:
        for p in fc.keyframe_points:
            p.co.x=fun(p.co.x)
            if p.interpolation!='CONSTANT':p.interpolation='LINEAR'
        fc.update()
def make(sc):
    if '翼角磨耗_v4' in sc:del sc['翼角磨耗_v4']
    timber.apply(sc);patina.apply(sc);luthier.detail()
    import finishing
    finishing.add()
    for o in c.cols['R0'].objects:
        if o.name.startswith('檐0.南｜') and '脊端轮廓' in o.name:
            m=o.modifiers.new('脊兽阴刻 · 钝化','SUBSURF');m.levels=1;m.render_levels=2
            tex=bpy.data.textures.new('陶面','CLOUDS');tex.noise_scale=.027;tex.noise_depth=2
            m=o.modifiers.new('颗粒与侵蚀','DISPLACE');m.texture=tex;m.strength=.0058
    def interp(f):return 312 if f<=190 else 421 if f>240 else 313+(f-191)*107/49
    def peg(f):return 504 if f<=240 else 673 if f>316 else 505+(f-241)*167/75
    for l in bpy.data.lights:
        if l.name.startswith(('铺板下漫射','庭院散射回填')):continue
        remap(l,peg if '卯孔' in l.name else interp)
    for o in sc.objects:
        if '斜光 · 尘' in o.name:remap(o,interp)
        if o.type=='LIGHT' and '日照' in o.name:
            for f,xyz,energy in [(1,(60,-47,27),6.65),(312,(60,-47,27),6.65),(313,(59,-27,22),4.2),(504,(59,-27,22),4.2),(505,(68,-4,41),6.3),(672,(68,-4,41),6.3),(673,(60,-47,27),6.65),(768,(60,-47,27),6.65)]:
                o.location=xyz;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
                o.data.energy=energy
                for ob,k in [(o,'rotation_euler'),(o.data,'energy')]:s.key(ob,k,f)
            s.straight(o);s.straight(o.data)
    for data in bpy.data.shape_keys:remap(data,lambda x:x+420)
    for name in [k for k in c.groups if k.startswith(('F','A','R'))]:
        o=c.groups[name]
        if s.lift(name,190)==0:continue
        for f in list(range(97,235))+[312,313,504,505]+list(range(672,757)):
            o.location.z=(s.lift if 505<=f<=672 else lift)(name,clock(f));s.key(o,'location',f)
        s.straight(o)
    hero=c.groups['hero']
    for f in [504,505,672,673]:
        hero.location.y=-c.levels[5]['r']-(9.4 if 505<=f<=672 else 0)
        s.key(hero,'location',f)
    s.straight(hero)
    for ob,delta in c.hero_parts:
        z=ob.location.z
        for f in range(505,673):
            ob.location.z=z+delta[2]*s.joint(clock(f))
            s.key(ob,'location',f)
        s.straight(ob)
    cam=stage.camera(sc,'主镜头 · 重见九层')
    cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=24;cam.data.dof.use_dof=True
    for f in range(1,769):
        spec,ap,focus=pick(f)
        stage.point(cam,*spec)
        if not 313<=f<=672:
            # 照片与三维前景各自标定。实塔近地与顶端的轴线在底片内向右错开约 8 像素。
            # 只校准前景相机横滚和中心，不把透视偏差冒充结构实测倾斜量。
            eye,tar,lens=spec
            stage.point(cam,(eye[0]*198.55/195.3617,eye[1]*198.55/195.3617,eye[2]),tar,lens)
            cam.rotation_euler.rotate_axis('Z',.0086)
            cam.data.shift_x=-.0049*lens/95.30931
        else:cam.data.shift_x=0
        s.key(cam.data,'shift_x',f)
        if focus:cam.data.dof.focus_distance=focus
        cam.data.dof.aperture_fstop=ap
        for o,k in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens'),(cam.data.dof,'focus_distance'),(cam.data.dof,'aperture_fstop')]:s.key(o,k,f)
    s.straight(cam);s.straight(cam.data)
    for f,title in [(1,'航拍底片'),(97,'剥离'),(229,'五明四暗'),(313,'斜撑'),(421,'檐铃'),(505,'柱头解体'),(601,'栽销入卯'),(673,'层层归位'),(757,'回到实景')]:sc.timeline_markers.new(title,frame=f)
    sc.frame_end=768;sc.frame_set(97)
    return cam,[]
def prepare(sc,f):
    wide=f<=312 or f>=673
    c.cols['site'].hide_render=wide;c.cols['base'].hide_render=wide
    sc.render.film_transparent=wide
    sc.view_settings.exposure=.53 if wide else .41
