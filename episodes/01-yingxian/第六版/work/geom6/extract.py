"""Replay the existing V4 Python geometry without bpy. Saved coordinates include the same timber.py south brace substitution. No source writes."""
import sys,types,math,inspect
from pathlib import Path
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parent
src=home.parents[2]/'第四版'/'code'
sys.path.insert(0,str(src))
import numpy as np
from scipy.spatial.transform import Rotation
from types import SimpleNamespace as NS
class Vector(np.ndarray):
    def __new__(cls,a):return np.asarray(a,dtype=float).view(cls)
    def normalized(self):return Vector(self/(np.linalg.norm(self) or 1.))
    def cross(self,other):return Vector(np.cross(self,other))
    @property
    def z(self):return self[2]
class Euler:
    def __init__(self,xyz):self.xyz=xyz
    def to_matrix(self):return Rotation.from_euler("xyz",self.xyz).as_matrix()
class Obj(dict):pass
sys.modules['bpy']=types.ModuleType('bpy')
m=types.ModuleType('mathutils');m.Vector=Vector;m.Euler=Euler
sys.modules['mathutils']=m
import common as c,frame,roofs,timber,dg
pool=[]
for k in ['A5','F5','R4']:c.cols[k]=k;c.groups[k]=k
def record(name,data,group,parent):
    o=Obj();o.group=group;o.name=name;o.data=data;o.location=(0,0,0);o.scale=(1,1,1);o.rotation_euler=NS(z=0)
    pool.append(o);return o
def data(self):return (self.v,self.f,self.keys)
c.ob=record;c.Batch.data=data
frame.mezzanine(5)
q=c.levels[5]; prev=c.levels[4];r=q['r'];ri=q['inner'];x=q['m']/2
lo=prev['z1']+frame.SOCKETS[4][0]+.5775;top=prev['zt']-.376
# Original beam replacement from timber._brace and _seat. Skip only shader and modifier assignments.
radial=next(o for o in pool if o.name=='A5 径向撑架 · 南')
v,f,keys=radial.data
dropped={i for i,a in enumerate(v) if abs(a[0]-x)<.25}
assert len(dropped)==32
keep=[j for j,face in enumerate(f) if not dropped.intersection(face)]
radial.data=(v,[f[j] for j in keep],[keys[j] for j in keep])
exec(inspect.getsource(timber._seat).split('    o=b.finish()')[0]+'    b.finish()\n',timber.__dict__)
timber._seat(c,r,ri,x,lo,top)
v,f,_,_=timber._geometry(r,ri,x,lo,top)
record('A5 南面 · 右斜撑',(v,f,['wood']*len(f)),'A5',None)
post=next(o for o in pool if o.name=='A5 平坐短柱 · 外槽 右平柱 · 南')
v,f,keys=post.data
v=np.asarray(v,dtype=float).copy()
for i,p in enumerate(v):
    a=(i%32)*math.pi/16
    k=1.+.006*math.cos(3*a+p[2])+.0025*math.sin(11*a-p[2]*1.8)
    p[0]=p[0]*k+.0028*p[2];p[1]=p[1]*k+.0017*math.sin(2.5*p[2])
post.data=v,f,keys
frame.deck('F5',q)
for b in roofs.sectors(4,9.94,12.85,39.603,42.375):
    for i in range(8):
        o=record('檐4.'+roofs.COMPASS[i]+'｜'+b.name,(b.verts,b.faces,b.ids),'R4',None)
        o.rotation_euler.z=i*math.pi/4
def dump(pool):
    all_t=[];all_m=[];all_l=[];all_o=[];memo={}
    for n,o in enumerate(pool):
        k=id(o.data)
        if k not in memo:
            v,f,keys=o.data
            v=np.asarray(v,dtype=np.float64)
            tri=[];mat=[]
            for face,key in zip(f,keys):
                for j in range(1,len(face)-1):
                    tri.append((face[0],face[j],face[j+1]));mat.append(key)
            memo[k]=v,np.asarray(tri,dtype=np.int32),np.asarray(mat,dtype='U12')
        v,tri,mat=memo[k]
        M=Rotation.from_euler('z',o.rotation_euler.z).as_matrix()
        p=(v*o.scale)@M.T+o.location
        all_t.append(np.asarray(p[tri],dtype=np.float32))
        all_m.append(mat);all_l.append(np.full(len(mat),o.group));all_o.append(np.full(len(mat),n,dtype=np.uint16))
    t=np.concatenate(all_t);m=np.concatenate(all_m);l=np.concatenate(all_l);obj=np.concatenate(all_o)
    assert t.shape==(len(m),3,3) and np.isfinite(t).all()
    mag=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    ok=mag>1e-10
    print('objects',len(pool),'faces',len(t),'removed',sum(~ok))
    t=t[ok];m=m[ok];l=l[ok];obj=obj[ok]
    for key in ('A5','F5','R4'):
        a=t[l==key];print(key,len(a),a.min(axis=(0,1)),a.max(axis=(0,1)),np.unique(m[l==key]))
    np.savez_compressed(home/'geometry.npz',verts=t,mat=m,layer=l,obj=obj,names=np.array([o.name for o in pool]))
dump(pool)
