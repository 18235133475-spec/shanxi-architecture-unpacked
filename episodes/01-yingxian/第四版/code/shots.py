"""三幕，七个机位。每个镜头的关键帧保存在工程中。无需自动执行脚本。"""
import bpy
from math import sin,cos,radians,pi
from mathutils import Vector
import common as c, stage
from stage import log,point,camera,settings,still,save,ROOT
def ease(frame,start,end):
    t=max(0,min(1,(frame-start)/(end-start)))
    return t*t*(3-2*t)
def orbit(a,r,z):
    a=radians(a)
    return (r*sin(a),-r*cos(a),z)
def lift(k,f):
    # 屋盖先升，下层依次跟随。每段相对间距始终非负，回收时反向合拢。
    if k in ('F0','R0','F1'):return 0.
    tier=int(k[-1]);typ=k[0]
    stop=(tier-1)*3+{'F':0,'R':1,'A':-1}[typ]
    v=0.
    for j in range(1,stop+1):
        dz=(1.52,6.05,3.48)[(j-1)%3] if j!=13 else 5.48
        lag=(13-j)*1.14
        v+=dz*ease(f,121+lag,171+lag)*(1-ease(f,312+j*.45,346+j*.45))
    return 0 if 191<=f<=240 else v
def joint(f):
    return ease(f,243,275)*(1-ease(f,282,315))
def hero_base(f):
    return Vector((1.8245,-c.levels[5]['r']-9.4,46.313+lift('F5',f)))
def display(f):
    q=joint(f); t=min(1.,max(0.,(f-241)/35))
    target=hero_base(f)+Vector((0,0,.60+.626*q))
    d=11.48+9.13*q
    th=radians(-11.8+4.5*t)
    return (target+Vector(orbit(51.-5.*t,d*cos(th),d*sin(th))),target,126.)
def close(f):
    # 从下方的斗口跟到迎面一枚栽销，焦点随销走，不让镜头穿过木件。
    q=joint(f); t=min(1.,max(0.,(f-277)/39))
    target=hero_base(f)+Vector((.096,-.181,.373+.381*q))
    dist=2.84+.96*ease(f,293,316)
    ang=radians(15.2-8.*t)
    return (target+Vector(orbit(35.-7.*t,dist*cos(ang),dist*sin(ang))),target,77.)
def film(f):
    if f<=36:
        t=(f-1)/35
        s=.47*t+.53*ease(f,1,36)
        return ((8.42-2.87*s,-28.74+3.55*s,3.13+3.02*s),(6.26-4.95*s,-17.94+2.1*s,4.77+3.13*s),41.-3*s)
    if f<=66:
        t=(f-37)/29
        return ((13.8-1.37*t,-23.5-.32*t,7.32+.8*t),(7.37-.14*t,-18,9.18+.15*t),72.+2*t)
    if f<=190:
        a=(f-67)/123
        rise=lift('R5',f)/49.68
        e=ease(f,46,117)
        return (orbit(28.-34.*a,88.+37.*e+81.*rise,7.55+1.13*e+34.6*rise),
                (0,0,31.62-1.40*e+26.6*rise),29.9+3.08*e)
    if f<=240:
        t=(f-191)/49
        return ((-1.12+1.35*t,-7.255+.27*t,40.94+.375*t),(1.83,-7.91-1.35*t,41.13+.68*t),31.5+6.6*t)
    if f<=276:return display(f)
    if f<=316:return close(f)
    s=ease(f,307,358)
    t=ease(f,303,360)
    h=lift('R5',f)
    return (orbit(-17.+9.*t,119.+1.68*h,6.1+.51*h),(0,0,30.15+h*.515),32.2)
def fstop(f):
    if f<=36:return 2.35
    if f<=66:return 1.5
    if f<=190:return 5.6
    if f<=240:return 2.85
    if f<=276:return .79
    if f<=316:return 3.45
    return 5.6
def key(obj,attr,f):
    obj.keyframe_insert(data_path=attr,frame=f)
def straight(o):
    if not o.animation_data:return
    for fc in o.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='LINEAR'
def animate(sc):
    for name in [k for k in c.groups if k.startswith(('F','A','R'))]:
        o=c.groups[name]
        if lift(name,190)==0:continue
        for f in list(range(121,192))+[240,241]+list(range(312,358)):
            o.location.z=lift(name,f);key(o,'location',f)
        straight(o)
    # 用匹配剪辑把原位铺作切到檐前展示区，避免穿越上部檩枋。
    hero=c.groups['hero']
    for f in [240,241,316,317]:
        hero.location.y=-c.levels[5]['r']-(9.4 if 241<=f<=316 else 0)
        key(hero,'location',f)
    straight(hero)
    for ob,delta in c.hero_parts:
        z=ob.location.z
        for t in (243,275,282,315):
            ob.location.z=z+delta[2]*joint(t)
            key(ob,'location',t)
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
    cam=camera(sc,'主镜头 · 见塔 ／ 拆塔 ／ 见木')
    for f in range(1,361):
        point(cam,*film(f))
        key(cam,'location',f);key(cam,'rotation_euler',f)
        key(cam.data,'lens',f);key(cam.data.dof,'focus_distance',f)
        if f in (1,36,37,66,67,190,191,240,241,276,277,316,317,360):
            cam.data.dof.use_dof=True
            cam.data.dof.aperture_fstop=fstop(f)
            key(cam.data.dof,'aperture_fstop',f)
    straight(cam);straight(cam.data)
    for f,title in [(1,'见塔 · 石台'),(37,'翼角风铎'),(67,'重檐'),(121,'拆塔 · 垂直分层'),(190,'明暗交叠'),(191,'平坐内外槽'),(241,'见木 · 柱头铺作'),(277,'栽销入卯'),(317,'归位'),(360,'全塔')]:
        sc.timeline_markers.new(title,frame=f)
    sc.frame_set(1)
    return cam
def fixed(sc):
    # 静帧可通过场景的相机下拉框复拍，镜头名同时注明所在时间。
    p=Vector((1.8245,-c.levels[5]['r']-9.4,46.313+lift('F5',284)))
    a=p+Vector((0.,0.,.667))
    views=[
        ('01_佛宫寺释迦塔',120,film(120)),
        ('02_台基仰望',1,((8.4,-37.,2.4),(1.2,-3.8,19.5),19.5)),
        ('03_八角攒尖俯视',90,(orbit(31.,54.,112.),(0,0,37.2),30.1)),
        ('04_五明四暗',190,(orbit(-10.,218.,52.),(0,0,56.8),33.4)),
        ('05_五层柱头拆解',275,display(275)),
        ('06_栌斗与栽销',281,close(281)),
        ('07_暗层撑架',215,film(215)),
        ('08_翼角与风铎',80,((16.4,-21.1,33.1),(5.41,-12.87,31.68),48.0)),
        ('09_柱头咬合',242,film(242)),
        ('10_南立面对照',120,((0,-185,32.885),(0,0,32.885),47.)),
    ]
    out=[]
    for name,f,args in views:
        cam=point(camera(sc,'静帧 '+name+' · 帧'+str(f)),*args)
        if name.startswith('10_'):cam.data.type='ORTHO';cam.data.ortho_scale=127.;cam.data.clip_start=125.
        cam.data.dof.use_dof=not name.startswith('10_')
        cam.data.dof.aperture_fstop=0.84 if name.startswith(('05','09')) else (5.6 if name.startswith('06') else 5.6)
        out.append((name,f,cam))
    return out
def make(sc,package):
    cam=animate(sc);views=fixed(sc)
    sc.camera=cam;sc.frame_set(120)
    settings(sc,1920,32)
    sc.render.filepath='//../06_正式视频/序列/'
    for area in bpy.data.screens['Layout'].areas if 'Layout' in bpy.data.screens else []:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=14
    sc['说明']='研究性可视化 · 米制。第120帧看全塔，190看五明四暗，275看柱头拆解，281看栽销，360复位。'
    sc['主尺度']='Shi et al. 2024, Buildings 14, 1472 · 表1/2 · CC BY 4.0 · 按八面均值重建'
    log('镜头',len(views),'分组',len(c.groups))
    if package: save(sc,package)
    return cam,views
def check(sc):
    d=ROOT/'07_研究与迭代报告'/'抽样复核'
    d.mkdir(exist_ok=True)
    cam,views=make(sc,None)
    settings(sc,960,10)
    for name,f,a in views:
        if not name.startswith(("04_","06_")):continue
        sc.camera=a;sc.frame_set(f)
        still(sc,d/(name+'.png'))
    sc.camera=cam
    for f in (37,52,66,120,190,241,275,277,316,317,360):
        sc.frame_set(f)
        still(sc,d/('F%03d.png'%f))
    sc.frame_set(120)
    log('镜头检查结束')
