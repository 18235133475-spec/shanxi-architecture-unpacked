"""在整塔工程中附一座独立的木作展示台，按组切换三类铺作。"""
import bpy
from math import radians,pi,cos,sin
from mathutils import Vector
from common import mats,ob
from stage import settings,log,ROOT,point
import dg,csv

NAME='木作台 · 柱头、补间、转角'
def make():
    if NAME in bpy.data.scenes:raise RuntimeError('当前文件已有木作台')
    sc=bpy.data.scenes.new(NAME)
    sc.use_fake_user=True
    sc.unit_settings.system='METRIC'
    settings(sc,1920,48)
    sc.frame_end=120
    sc.render.filepath='//../04_静帧渲染/木作台/'
    sc['用法']='左起柱头、补间、转角。帧 1 看合拢，帧 60 看拆分，帧 120 复位。'
    sc['范围']='取材自五层外槽。补间与转角只表达构造关系，销孔等细节含推断。'
    def group(title):
        col=bpy.data.collections.new(title);sc.collection.children.link(col);return col
    studio=group('展台与灯光')
    w=bpy.data.worlds.new('木作台 · 反射');sc.world=w;w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.44,.48,.51,1);bg.inputs[1].default_value=.47
    # 连续的弧形地坪，光线落在圆弧上，避免水平分界穿过木件。
    profile=[(-30,-.001),(3.,-.001)]+[(3.+3*sin(t*pi/40),2.999-3*cos(t*pi/40)) for t in range(1,21)]+[(6.,36.)]
    v=[(x,y,z) for y,z in profile for x in (-40.,40.)]
    mesh=bpy.data.meshes.new('弧地');mesh.from_pydata(v,[],[(k,k+1,k+3,k+2) for k in range(0,len(v)-2,2)])
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    paper=bpy.data.materials.new('木作台 · 石青');paper.use_nodes=True
    shader=next(n for n in paper.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(.034,.058,.067,1.)
    shader.inputs['Roughness'].default_value=.86
    paper.diffuse_color=(.043,.071,.083,1.)
    mesh.materials.append(paper)
    ob('曲面展台',mesh,studio)
    def soft(name,where,energy,size,tint,target):
        data=bpy.data.lights.new(name,'AREA');data.shape='DISK';data.size=size
        data.energy=energy;data.color=tint
        o=ob(name,data,studio);o.location=where
        o.rotation_euler=(Vector(target)-Vector(where)).to_track_quat('-Z','Y').to_euler()
    soft('暖光',(-4.8,-4.6,6.6),1180,4.4,(1.,.84,.68),(0,0,.7))
    soft('天光',(4.6,-3.1,4.2),585,4.1,(.73,.86,1.),(1.3,0,1.))
    soft('轮廓光',(.5,3.75,5.5),1200,3.6,(1.,.84,.66),(0,0,1.3))
    cam=ob('镜头 · 三类铺作',bpy.data.cameras.new('八十五毫米'),studio)
    point(cam,(.26,-18.15,6.4),(0,0,.95),80.)
    sc.camera=cam
    choices={k:mats['close_'+k] for k in ('wood','dark','light')}
    rows=[]
    for i,(kind,desc,angle) in enumerate((('pillar','柱头',-24),('inter','补间',-18),('corner','转角',12))):
        g=group('木作台｜'+desc+'铺作')
        pivot=ob('总控 · '+desc,None,g)
        pivot.rotation_euler.z=radians(angle);pivot.location.x=(i-1)*2.49
        for obj,d in dg.build(pivot,g,choices,kind=kind,detail=True):
            from photo import grain
            grain(obj.data,[(0,len(obj.data.polygons),(1,0,0),0,len(obj.data.vertices))])
            obj.name='展台 '+desc+' '+obj.name.split('.',1)[-1]
            rows.append([desc,obj.name,obj['部类'],round(obj.location.z,6),round(d[2],6)])
            z=obj.location.z
            for f,t in [(1,0),(12,0),(54,1),(66,1),(108,0),(120,0)]:
                obj.location.z=z+t*d[2];obj.keyframe_insert(data_path='location',index=2,frame=f)
            for fc in obj.animation_data.action.fcurves:
                for pt in fc.keyframe_points:
                    pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
    for title,f in [('合拢',1),('开始拆解',12),('承托 · 穿插',54),('归位',108)]:sc.timeline_markers.new(title,frame=f)
    with (ROOT/'07_研究与迭代报告'/'木作台构件清单.csv').open('w',encoding='utf-8-sig') as fo:
        wr=csv.writer(fo);wr.writerow(['类别','木件名称','部类','对象原点高 m','抬升量 m']);wr.writerows(rows)
    log('木作台独立件',len(rows))
    sc.frame_set(60);return sc

def render_pair(sc):
    for f,name in [(1,'11_三类铺作合拢'),(60,'12_三类铺作拆解')]:
        if bpy.context.scene!=sc:bpy.context.scene.frame_set(f)
        sc.frame_set(f)
        sc.view_layers[0].update()
        log('观察场景时间',bpy.context.scene.frame_current,sc.frame_current)
        sc.render.filepath=str(ROOT/'04_静帧渲染'/(name+'.png'))
        if 'FINISHED' not in bpy.ops.render.render(write_still=True,scene=sc.name):raise RuntimeError(name)
        log('木作台渲染',name)
    sc.render.filepath='//../04_静帧渲染/木作台/'

def skeleton(tower):
    """取第三明层原网格，隐去格扇和铺板。静态分析场景分离对象变换。"""
    sc=bpy.data.scenes.new('柱网台 · 三层双槽')
    sc.use_fake_user=True
    sc.unit_settings.system='METRIC'
    settings(sc,1920,64)
    sc.frame_end=1
    sc.render.filepath='//../04_静帧渲染/柱网/'
    sc['用法']='同一层的 24 根外柱、8 根内柱以及横向联络。为看清柱脚，撤去铺板和门窗。'
    w=bpy.data.worlds.new('匠作 · 绢底');sc.world=w;w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.92,.86,.79,1);bg.inputs[1].default_value=.67
    u=sc.collection
    tower.frame_set(97)
    n=0;count=0
    for o in list(tower.objects):
        if o.type=='LIGHT':
            u.objects.link(o);continue
        if not o.name.startswith('F3 ') or o.type!='MESH':continue
        if any(tag in o.name for tag in ('格扇','铺板','匾框','栏杆')): continue
        dup=ob('三层解读 '+o.name,o.data,u)
        dup.matrix_world=o.matrix_world.copy()
        dup.location.z-=26.973
        if o.get('构件类别')=='明层主柱':count+=1
        n+=1
    assert count==32
    log('柱网台',n,'物体',count,'根柱')
    floor=bpy.data.meshes.new('绢底')
    floor.from_pydata([(-200,-200,-.022),(200,-200,-.022),(200,200,-.022),(-200,200,-.022)],[],[(0,1,2,3)])
    mat=bpy.data.materials.new('生绢');mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.57,.56,.514,1.);bs.inputs['Roughness'].default_value=.89
    floor.materials.append(mat);ob('地面',floor,u)
    cam=ob('镜头 · 第三明层',bpy.data.cameras.new('正交轴测'),u)
    point(cam,(17,-51,35),(0,0,2.15),62.)
    cam.data.type='ORTHO';cam.data.ortho_scale=37.9;sc.camera=cam
    sc.frame_set(1)
    return sc

def render_frame(sc):
    sc.render.filepath=str(ROOT/'04_静帧渲染'/'13_第三明层双槽柱网.png')
    if 'FINISHED' not in bpy.ops.render.render(write_still=True,scene=sc.name):raise RuntimeError(sc.name)
    sc.render.filepath='//../04_静帧渲染/柱网/'
    log('柱网台渲染完成')
