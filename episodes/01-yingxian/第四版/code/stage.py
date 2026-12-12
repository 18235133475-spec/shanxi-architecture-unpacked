"""应县木塔研究模型。通过 Blender 脚本工作区运行。仅用于新的默认场景。"""
import sys,os,time,traceback,importlib,resource
from pathlib import Path
import bpy
from mathutils import Vector
from math import pi,cos,sin,radians
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent
LOG=ROOT/'07_研究与迭代报告'/'渲染实测.log'
def log(*items):
    with LOG.open('a',encoding='utf8') as f:
        print(time.strftime('%Y-%m-%d %H:%M:%S'),*items,'· RSS高水位 %.2f GiB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**3),file=f)
def settings(sc,w=1280,samples=8):
    sc.render.engine='BLENDER_EEVEE_NEXT'
    sc.render.fps=24;sc.render.fps_base=1
    sc.render.resolution_percentage=100
    sc.render.resolution_x=w;sc.render.resolution_y=int(w*9/16)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.image_settings.compression=18
    sc.render.film_transparent=False
    sc.render.use_file_extension=True
    sc.render.use_overwrite=True; sc.render.use_placeholder=False
    sc.render.use_motion_blur=False
    sc.eevee.taa_render_samples=samples
    sc.eevee.taa_samples=8
    sc.eevee.use_shadows=True
    if hasattr(sc.eevee,'use_gtao'):sc.eevee.use_gtao=True
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=0.
    sc.frame_start=1;sc.frame_end=360;sc.frame_step=1
def camera(sc,name):
    data=bpy.data.cameras.new(name)
    data.sensor_width=36;data.clip_start=.045;data.clip_end=1200
    cam=c.ob(name,data,c.cols['stage'])
    sc.camera=cam
    return cam
def point(cam,eye,target,lens):
    cam.location=eye;delta=Vector(target)-Vector(eye)
    cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.dof.focus_distance=delta.length
    return cam
def still(sc,path):
    sc.render.filepath=str(path)
    bpy.context.view_layer.update()
    t0=time.perf_counter();log('开始',Path(path).name,sc.render.resolution_x,sc.eevee.taa_render_samples,'采样')
    bpy.ops.render.render(write_still=True)
    log('完成',Path(path).name,round(time.perf_counter()-t0,3),'秒')
def reset(sc):
    if sc.get('TS1056')!=1:
        assert all(o.type in ('CAMERA','LIGHT') or o.name in ('Cube','立方体') for o in sc.objects) and len(sc.objects)<=3,'请使用空白场景或默认立方体场景'
        assert not bpy.data.filepath,'为避免影响已有文件，请新建默认场景'
    assert len(bpy.data.scenes)==1
    sc['TS1056']=1
    for obj in list(sc.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for col in list(bpy.data.collections):bpy.data.collections.remove(col)
    for ids in [bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.materials,bpy.data.actions]:
        for data in list(ids):
            if not data.users:ids.remove(data)
    sc.camera=None;sc.timeline_markers.clear()
    sc.name='佛宫寺 · 释迦塔'
    sc.unit_settings.system='METRIC'
    sc.frame_set(1)
def assembly(sc,structure_only=False):
    global c
    if str(HERE) not in sys.path:sys.path.insert(0,str(HERE))
    for mod in ('common','finish','frame','facade','site_model','roofs','dg','spire','shots','district','distant','surface','study','inspect_model','photo','signage','grove','forecourt','air'):
        if mod in sys.modules and Path(getattr(sys.modules[mod],'__file__','') or '').parent.resolve()==HERE:del sys.modules[mod]
    import common as c,finish,frame,site_model,roofs,spire
    reset(sc)
    bpy.data.orphans_purge(do_recursive=True)
    settings(sc);c.create_groups();finish.palette()
    log('材质',len(c.mats))
    frame.build()
    log('梁架',c.count,'朵，近景',len(c.hero_parts),'件')
    assert len(c.hero_parts)==26
    if not structure_only:
        import facade
        facade.build()
    import district
    site_model.build()
    if (HERE/'signage.py').exists():
        import signage
        signage.build()
    import forecourt
    forecourt.add()
    district.build()
    log('首次试装 · 暂不挂门窗' if structure_only else '院落及立面完成')
    for i,params in enumerate(((11.62,18.,9.15,12.15),(11.30,15.44,13.824,16.72),
        (10.94,14.58,22.57,25.5),(10.50,13.49,31.321,34.21),(9.94,12.85,39.603,42.375),(1.11,12.25,47.40,53.17))):
        k='R'+str(i)
        roofs.build(c.groups[k],c.cols[k],c.mats,i,*params)
    spire.build(c.groups['R5'],c.cols['R5'],c.mats,12.25,47.40)
    finish.lighting(sc)
    import surface
    surface.apply(sc)
    bpy.context.view_layer.update()
    log('当前场景',len(sc.objects),'对象',len(bpy.data.meshes),'网格',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'多边形',sc.statistics(bpy.context.view_layer))
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_distance=97;sp.region_3d.view_location=(0,0,31);sp.clip_end=1400
                sp.region_3d.view_rotation=Vector((-.33,1,-.22)).to_track_quat('-Z','Y')
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
def save(sc,path):
    prev=bpy.context.preferences.filepaths.save_version
    try:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        log('保存工程',path.name)
    finally:bpy.context.preferences.filepaths.save_version=prev
def test(sc):
    d=ROOT/'07_研究与迭代报告'/'复测'
    d.mkdir(exist_ok=True)
    cam=camera(sc,'试机')
    point(cam,(30,-114,19),(0,0,31.9),32)
    settings(sc,1280,8)

    still(sc,d/'whole.png')
    point(cam,(-13,-33,32),(0,-9,30.6),48)
    still(sc,d/'detail.png')
    hero=c.groups['hero']
    hero.location.y-=9
    for o,move in c.hero_parts:o.location.z+=.84*move[2]
    p=hero.location.copy();p.z+=1.
    point(cam,p+Vector((3.25,-4,1.72)),p,39)
    cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.7
    still(sc,d/'joint.png')
def compare(sc):
    d=ROOT/'07_研究与迭代报告'/'复测'
    d.mkdir(exist_ok=True)
    cam=camera(sc,'样片 · 西南侧')
    point(cam,(21,-104,10.2),(0,0,30.3),28)
    settings(sc,1280,12)

    pref=bpy.context.preferences.addons['cycles'].preferences
    old=pref.compute_device_type;pref.compute_device_type='METAL';pref.refresh_devices()
    flags=[a.use for a in pref.devices]
    try:
        log('测试设备',[(a.type,a.name) for a in pref.devices])
        for a in pref.devices:a.use=a.type=='METAL'
        assert any(a.use for a in pref.devices)
        for engine in ['EEVEE','METAL']:
            sc.render.engine='CYCLES' if engine=='METAL' else 'BLENDER_EEVEE_NEXT'
            sc.cycles.samples=12;sc.cycles.device='GPU';sc.cycles.use_denoising=True
            sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=1
            sc.cycles.use_adaptive_sampling=False
            point(cam,(21,-104,10.2),(0,0,30.3),28)
            still(sc,d/('compare_'+engine+'.png'))
            point(cam,(-11,-35,24),(0,-10,23),48)
            still(sc,d/('near_'+engine+'.png'))
    finally:
        for a,f in zip(pref.devices,flags):a.use=f
        pref.compute_device_type=old
        settings(sc)
