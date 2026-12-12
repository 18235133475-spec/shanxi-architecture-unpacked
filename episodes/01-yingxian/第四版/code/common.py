"""米制组装。每个八角面共用基础网格，世界南面为 -Y。"""
from pathlib import Path
from math import cos,sin,tan,pi
import csv
import bpy
from mathutils import Vector,Euler
import dg
ROOT=Path(__file__).resolve().parents[1]
measures=next((ROOT/'01_参考资料'/'测绘图纸').glob('02_*.csv'))
with measures.open(encoding='utf-8-sig') as stream:
    raw=list(csv.reader(stream))[1:]
levels=[dict(w=float(r[1])/1000,m=float(r[2])/1000,r=float(r[1])/2000/tan(pi/8),
    inner=float(r[9] or 0)/2000/tan(pi/8),
    z0=float(r[16])/1000,z1=float(r[17])/1000,ze=float(r[18])/1000,zt=float(r[19])/1000) for r in raw]
assert len(levels)==6 and levels[5]['zt']==53.17
directions=('南','东南','东','东北','北','西北','西','西南')
groups={};cols={};mats={};templates={};hero_parts=[];count=0
def addcol(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def ob(name,data,col,parent=None):
    o=bpy.data.objects.new(name,data)
    col.objects.link(o)
    if parent is not None:o.parent=parent
    if data is None:o.empty_display_size=.33
    return o
def create_groups():
    for key,title in [('site','00｜寺院与远景'),('base','01｜两重台明'),('F0','02｜副阶回廊'),('R0','03｜副阶檐')]+sum(([('F%d'%i,'%02d｜%s明层'%(i*3+1,'一二三四五'[i-1])),('R%d'%i,'%02d｜%s层檐架'%(i*3+2,'一二三四五'[i-1]))]+([('A%d'%(i+1),'%02d｜%s层平坐 · 暗层'%(i*3+3,'一二三四五'[i]))] if i<5 else []) for i in range(1,6)),[])+[('hero','18｜五层南面东柱 · 逐件拆分'),('stage','19｜镜头与日光')]:
        cols[key]=addcol(title)
        groups[key]=ob('总控 '+key+' '+title[3:],None,cols[key])
def mesh_data(name,v,f,keys):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    for m in dict.fromkeys(keys): me.materials.append(mats[m])
    if len(me.materials)>1:
        idx={m:i for i,m in enumerate(dict.fromkeys(keys))}
        me.polygons.foreach_set('material_index',[idx[k] for k in keys])
    me.update()
    return me
class Batch:
    def __init__(self,name,group):
        self.name=name;self.group=group;self.v=[];self.f=[];self.keys=[];self.timber=[]
    def mesh(self,verts,faces,mat,along=None):
        if mat in ('red','wood','dark','light','black','paint'):
            self.timber.append((len(self.f),len(faces),along,len(self.v),len(verts)))
        k=len(self.v)
        self.v.extend(verts)
        for face in faces:
            self.f.append(tuple(i+k for i in face))
            self.keys.append(mat)
    def box(self,center,size,mat,angle=0):
        x,y,z=center; a,b,h=[t/2 for t in size]
        c,s=cos(angle),sin(angle)
        v=[(x+u*c-w*s,y+w*c+u*s,z+t) for t in (-h,h) for u,w in ((-a,-b),(a,-b),(a,b),(-a,b))]
        self.mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat, (0,0,1) if h>=max(a,b) else ((c,s,0) if a>b else (-s,c,0)))
    def _sweep(self,a,b,profile,mat):
        a,b=Vector(a),Vector(b)
        d=(b-a).normalized()
        e=Vector((0,0,1)).cross(d).normalized() if abs(d.z)<.99999 else Vector((1,0,0))
        h=d.cross(e).normalized()
        n=len(profile)
        self.mesh([tuple(p+x*e+y*h) for p in (a,b) for x,y in profile],
            [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,d)
    def beam(self,p1,p2,width,height,mat):
        w,h=width/2,height/2
        self._sweep(p1,p2,[(-w,-h),(w,-h),(w,h),(-w,h)],mat)
    def cyl(self,p1,p2,r,mat,n=12):
        self._sweep(p1,p2,[(r*cos(2*pi*j/n),r*sin(2*pi*j/n)) for j in range(n)],mat)
    def data(self):
        me=mesh_data(self.name,self.v,self.f,self.keys)
        if self.timber:
            import photo
            photo.grain(me,self.timber)
        return me
    def finish(self,repeat=1):
        if not self.v:return []
        me=self.data()
        made=[]
        for i in range(repeat):
            o=ob(self.group+' '+self.name+(' · '+directions[i] if repeat>1 else ''),me,cols[self.group],groups[self.group])
            o.rotation_euler.z=i*pi/4
            made.append(o)
        return made
def bracket(group,kind,xyz,angle,scale=(1,1,1),repeat=8):
    global count
    detail=(group=='F0')
    key=(kind,detail)
    if key not in templates:
        batch=Batch('整朵 · '+kind,group)
        for p in dg.pieces(kind,detail):
            rot=Euler(p['euler']).to_matrix();tr=Vector(p['xyz'])
            batch.mesh([tuple(rot@Vector(v)+tr) for v in p['verts']],p['faces'],p['material'],rot@Vector((1,0,0)))
        templates[key]=batch.data()
    x,y,z=xyz
    for i in range(repeat):
        a=i*pi/4; s=sin(a);c=cos(a); count+=1
        if group=='F5' and kind=='pillar' and i==0 and x>0 and angle==0:
            hero=groups['hero'];hero.parent=groups['F5']; hero.location=xyz;hero.scale=scale
            hero_parts.extend(dg.build(hero,cols['hero'],{k:mats['close_'+k] for k in ('wood','light','dark')}))
            continue
        o=ob(group+' '+directions[i]+' '+('柱头' if kind.startswith('pillar') else '转角' if kind.startswith('corner') else '补间')+'铺作',templates[key],cols[group],groups[group])
        o.location=(x*c-y*s,x*s+y*c,z)
        o.rotation_euler.z=a+angle;o.scale=scale
        o['样式']=kind
        if detail and i in (0,1,7):
            b=o.modifiers.new('露明拱材收棱','BEVEL');b.width=.0095;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.37
            b.use_clamp_overlap=False;b.harden_normals=True
            n=o.modifiers.new('木面法线','WEIGHTED_NORMAL');n.keep_sharp=True
