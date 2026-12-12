"""Run python3 -B joint_check.py from code. No Blender launch, no scene writes.
Tests pre-modifier hero geometry, all 26 pieces. q ranges over the full shared
explosion amount. The algorithm uses actual warped cells, not voxel approximation.
"""
from pathlib import Path
from itertools import product,combinations
from math import pi,sin,cos
import sys,ast,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
CODE=ROOT/'code'
sys.path.insert(0,str(CODE))
import dg

def fragments(name,accept,env):
    body=ast.parse((CODE/name).read_text()).body
    exe=ast.Module(body=[n for n in body if accept(n)],type_ignores=[])
    exec(compile(exe,name,'exec'),env)
    return env

shots=fragments('shots.py',lambda n:isinstance(n,ast.FunctionDef) and n.name in ('ease','joint'),{})
seat=fragments('frame.py',lambda n:isinstance(n,ast.Assign) and n.targets[0].id=='SOCKETS',{})['SOCKETS'][5]
assert seat[0]==dg.SEAT['pillar'] and seat[1]==dg.JUMP
print('F5 height/jump',seat[:2])
from sequence import clock
frames=np.arange(505,673)
qs=np.array([shots['joint'](clock(int(f))) for f in frames])
assert qs.min()==0 and qs.max()==1
cells=[];voids=[]
def watch(frame,event,arg):
    if frame.f_code is dg._solid.__code__ and event=='return':
        d=frame.f_locals
        warp=d['warp'];A,B,C=d['A'],d['B'],d['C']
        cells.append(np.array([[warp(A[i+a],B[j+b],C[k+c]) for a,b,c in product(range(2),repeat=3)]
                     for i,j,k in sorted(d['filled'])]))
        voids.append(d['voids'])
sys.setprofile(watch)
parts=dg.pieces('pillar',True)
sys.setprofile(None)
assert len(parts)==len(cells)==26
def rot(p):
    x,y,z=p['euler']
    assert x==0
    return np.array(((cos(z),-sin(z),0.),(sin(z),cos(z),0.),(0.,0.,1.))) @ np.array(((cos(y),0.,sin(y)),(0.,1.,0.),(-sin(y),0.,cos(y)))).round(12)

moves=np.array([p['delta'][2] for p in parts])
assert all(p['delta'][:2]==(0,0) for p in parts)
CORNERS=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]
EDGES=[(a,a^k) for a in range(8) for k in (1,2,4) if a<(a^k)]
def units(v):
    lengths=np.linalg.norm(v,axis=-1,keepdims=True)
    return np.divide(v,lengths,out=np.zeros_like(v),where=lengths>1e-13)
for i,p in enumerate(parts):
    cells[i]=cells[i]@rot(p).T+p['xyz']
    # Verify each cell has planar sides and is convex. Every mesh vertex
    # must be a transformed corner of an actual filled cell.
    v=cells[i]
    a,b,c,d=[v[:,[k[y] for k in CORNERS],:] for y in range(4)]
    normal=units(np.cross(b-a,d-a))
    assert np.abs(np.sum((c-a)*normal,axis=2)).max()<1e-10
    assert np.abs(normal).sum(axis=2).min()>.95
    signed=normal@v.transpose(0,2,1)-np.sum(normal*a,axis=2,keepdims=True)
    assert np.minimum(signed.max(axis=2),-signed.min(axis=2)).max()<1e-10
    cv=set(map(tuple,v.reshape(-1,3).round(9)))
    mv=set(map(tuple,(np.array(p['verts'])@rot(p).T+p['xyz']).round(9)))
    assert mv<=cv
print('cells',sum(map(len,cells)),'pairs',len(list(combinations(parts,2))))
low=[v.min(axis=1) for v in cells];high=[v.max(axis=1) for v in cells]
# Strict penetration threshold of 0.01 micrometre. Equality is resting contact.
eps=1.e-8
def broad(tol):
    for i,j in combinations(range(len(parts)),2):
        d=moves[i]-moves[j]
        ai,bi,aj,bj=low[i],high[i],low[j],high[j]
        if np.any((bi.max(axis=0)-aj.min(axis=0)+[0,0,max(0,d)])<tol):continue
        if np.any((bj.max(axis=0)-ai.min(axis=0)+[0,0,max(0,-d)])<tol):continue
        for start in range(0,len(ai),128):
            u=slice(start,start+128)
            mask=(bi[u,0,None]-aj[:,0]>=tol)&(bj[:,0]-ai[u,0,None]>=tol)
            mask&=(bi[u,1,None]-aj[:,1]>=tol)&(bj[:,1]-ai[u,1,None]>=tol)
            mask&=(bi[u,2,None]-aj[:,2]+max(d,0)>=tol)&(bj[:,2]-ai[u,2,None]+max(-d,0)>=tol)
            ii,jj=np.nonzero(mask)
            if len(ii):yield i,j,ii+start,jj

def sat(v,w,d,tol):
    # Candidate separating axes for two convex polyhedra, incl. edge crosses.
    def axes_of(x):
        a,b,_,k=x[np.array(CORNERS)].transpose(1,0,2)
        edges=units(np.array([x[j]-x[i] for i,j in EDGES]))
        return units(np.cross(b-a,k-a)),edges
    nv,ev=axes_of(v);nw,ew=axes_of(w)
    axes=np.vstack((nv,nw,units(np.cross(ev[:,None,:],ew)).reshape(-1,3)))
    axes=axes[(axes**2).sum(axis=1)>.9]
    av,bv=v@axes.T,w@axes.T
    start=np.r_[av.max(axis=0)-bv.min(axis=0),bv.max(axis=0)-av.min(axis=0)]
    slope=d*np.r_[axes[:,2],-axes[:,2]]
    # For an overlap, all signed interval depths must exceed tol at the same q.
    positive=slope>1e-12;negative=slope<-1e-12
    if (start[~(positive|negative)]<=tol).any():return None
    lo=max(0.,np.max((tol-start[positive])/slope[positive],initial=-np.inf))
    hi=min(1.,np.min((tol-start[negative])/slope[negative],initial=np.inf))
    if hi<=lo:return None
    depth=np.min(start[:,None]+slope[:,None]*qs[None,:],axis=0)
    return lo,hi,depth
def collisions(tol):
    total=0;hits={};candidates={}
    for i,j,u,v in broad(tol):
        total+=len(u);candidates.setdefault((i+1,j+1),0)
        candidates[i+1,j+1]+=len(u)
        for a,b in zip(u,v):
            result=sat(cells[i][a],cells[j][b],moves[i]-moves[j],tol)
            if result is None:continue
            hits.setdefault((i+1,j+1),[]).append(result)
    print('Threshold (mm)',tol*1000,'tested cells',total,'candidate pairs',len(candidates),
          'overlap pairs',len(hits))
    for pair,results in hits.items():
        dep=np.array([r[-1] for r in results]).max(axis=0)
        if tol>0:print(pair,'intersecting cells',len(results),'frames',list(frames[dep>tol]),'depth(mm)',1000*dep.max())
    return hits
hits=collisions(eps)
assert not hits
print('AABB false positives by part number:',[(i+1,j+1,len(u)) for i,j,u,v in broad(eps)])
# Nominal nearest gap in the two AABB false positives. Independent of frame
# sampling. Find least isotropic SAT interval dilation to reach contact.
for i,j in [(11,15),(13,15)]:
    def possible(t):
        for a in cells[i]:
            for b in cells[j]:
                if sat(a,b,moves[i]-moves[j],-t) is not None:return True
        return False
    lo=0;hi=.003
    assert possible(hi)
    for n in range(20):
        mid=(lo+hi)/2
        if possible(mid):hi=mid
        else:lo=mid
    print('lower bound on minimum distance across stroke (mm)',i+1,j+1,round(lo*1000,5))


def match_pin(pidx,host,above):
    # Use host's actual mesh vertices to cross-check both corners of each
    # nominal blind bore, independently of _solid()'s clearances.
    p=parts[host]; verts=np.array(p['verts'])@rot(p).T+p['xyz']
    bot=low[pidx].min(axis=0);top=high[pidx].max(axis=0)
    centre=(bot+top)[:2]/2
    alternate=[]
    for x0,x1,y0,y1,z0,z1 in voids[host]:
        relative=np.array(list(product((x0,x1),(y0,y1),(z0,z1))))
        v=relative@rot(p).T+p['xyz']
        if max(x1-x0,y1-y0)<.1 and np.linalg.norm(v.mean(axis=0)[:2]-centre)<1e-8:alternate.append((x0,x1,y0,y1,z0,z1,v))
    assert len(alternate)==1
    x0,x1,y0,y1,z0,z1,v=alternate[0]
    edge0=v.min(axis=0)[:2];edge1=v.max(axis=0)[:2]
    slack=np.r_[bot[:2]-edge0,edge1-top[:2]]
    assert np.max(np.abs(slack-.00075))<1e-8
    surface=verts[:,2].min() if above else verts[:,2].max()
    floor=surface+z1 if above else verts[:,2].min()+z0
    for x,y,z in product(*zip(edge0,edge1),(surface,floor)):
        assert np.min(np.linalg.norm(verts-[x,y,z],axis=1))<1e-8,(x,y,z)
    endgap=floor-top[2] if above else bot[2]-floor
    assert abs(endgap-.001)<1e-8
    depth0=top[2]-surface if above else surface-bot[2]
    travel=moves[host]-moves[pidx] if above else moves[pidx]-moves[host]
    assert travel>depth0
    free=frames[travel*qs>depth0]
    # Diagnostic key frames below are nominal. Blender uses AUTO_CLAMPED
    # handles, so only q-space tests are treated as authoritative.
    print(' pin #%02d → #%02d %s | hole %.2f x %.2f mm | insertion %.2f mm | end %.2f mm | fully open gap %.2f mm | disengaged q>%.6f ≈ f%d…%d'%
        (pidx+1,host+1,('upper' if above else 'lower'),*((edge1-edge0)*1000),
        depth0*1000,endgap*1000,(travel-depth0)*1000,depth0/travel,free[0],free[-1]))
    return depth0/travel
for pin,below,above in [(2,4,10),(3,4,10),(5,7,11),(6,7,11),(8,10,12),(9,10,14)]:
    assert parts[pin-1]['role']=='销'
    a=match_pin(pin-1,below-1,False)
    b=match_pin(pin-1,above-1,True)
    print('  Full extraction threshold %.6f'%max(a,b))
print('Scope: pre-modifier geometry only. No Blender, no scene file writes.')


# Conservative supplementary estimates using the current build function's
# requested dimensions. This is intentionally separate from the mesh test.
# It ignores Blender's bevel clamping, noise realization and corner miters.
tree=ast.parse((CODE/'dg.py').read_text())
def read_request(key,i):
    assignments=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and
        any(ast.unparse(t)==key for t in n.targets)]
    assert len(assignments)>=1
    return eval(compile(ast.Expression(assignments[0].value),'dg.py','eval'),
                {'__builtins__':{}},{'i':i-1,'p':parts[i-1]})
print('Diagnostic only: ideal unclamped quarter-circle bevel, nominal noise range [0,1].')
for pin,below,above in [(2,4,10),(3,4,10),(5,7,11),(6,7,11),(8,10,12),(9,10,14)]:
    for receiver in (below,above):
        rp=read_request('b.width',pin);rh=read_request('b.width',receiver)
        margin=dg.CLEAR-(rh-rp)*(1-.5**.5)
        dev=(read_request('ds.strength',pin)+read_request('ds.strength',receiver))*.5
        print('pin #%02d host #%02d: estimated per-axis diagonal margin %.3f mm; maximum opposed displacement %.3f mm'%(pin,receiver,margin*1000,dev*1000))
