"""外露棱角与风铎"""
import bpy
from common import mats,cols,ob
from finish import tree,ramp,rgb
from mathutils import Vector

def apply(sc):
    import photo
    photo.apply(sc)
    # 近景建筑构件留极小圆棱，让朝阳在转角有连续的明暗变化。
    for o in sc.objects:
        if o.type!='MESH' or not o.parent:continue
        if not any(word in o.name for word in ('副阶廊柱','踏道','月台','副阶回廊搭牵','径向撑架','弦向斜撑','柱脚环枋')):continue
        if o.name.startswith('A') and not o.name.startswith('A5'):continue
        b=o.modifiers.new('微倒棱 · 边缘收光','BEVEL')
        b.width=.006 if '踏道' in o.name or '月台' in o.name else .0042
        b.segments=2;b.limit_method='ANGLE';b.angle_limit=.45;b.harden_normals=True
        b.use_clamp_overlap=True
        n=o.modifiers.new('保持木面','WEIGHTED_NORMAL');n.keep_sharp=True
    # 风叶在铜铃下端轻摆，悬梁和铜铃本体保持原位。只动画特写角，避免整塔同步。
    from math import sin,cos,pi
    bell=next(o for o in sc.objects if o.get('屋面序')==0 and '风铎' in o.name and abs(o.rotation_euler.z)<.00001)
    bell.data=bell.data.copy()
    bell['共享网格']='副阶南面翼角单独制作风叶动作'
    original=bell.shape_key_add(name='悬垂')
    for j in range(2):
        key=bell.shape_key_add(name='风叶 '+str(j+1))
        key.slider_min=-1;key.slider_max=1
        end=(j+1)*len(bell.data.vertices)//2
        points=list(range(end-16,end));origin=sum((original.data[i].co for i in points[-4:]),Vector((0,0,0)))/4
        for i in points:
            x,y,z=original.data[i].co-origin
            k=.126 if j==0 else .155
            key.data[i].co=origin+Vector((cos(k)*x-sin(k)*z,y,sin(k)*x+cos(k)*z))
        for f in range(1,101):
            t=(f-1)/24.
            val=sin(2*pi*t/(1.18 if not j else .96)+j*.43)*(.8+.18*cos(t*2.1))*(min(1.,(100-f)/24.))
            key.value=val;key.keyframe_insert(data_path='value',frame=f)
