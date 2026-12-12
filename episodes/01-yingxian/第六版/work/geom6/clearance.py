from pathlib import Path
import numpy as np
import json
root=Path(__file__).resolve().parent
f=np.load(root/'geometry.npz')
v=f['verts'].astype(np.float64)
m=f['mat'];l=f['layer'];owner=f['names'][f['obj']]
p=json.loads((root.parent/'path.json').read_text())
def pttri(t):
    a,b,c=np.moveaxis(t,1,0)
    ab,ac=b-a,c-a
    n=np.cross(ab,ac)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-14)
    inside=np.ones(n.shape[0],bool)
    dist=np.full(n.shape[0],np.inf)
    for u,w in ((a,b),(b,c),(c,a)):
        d=w-u
        inside&=(np.sum(n*np.cross(u,w),axis=1)>=0.)
        y=u-np.clip(np.sum(u*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1.e-14),0,1)[:,None]*d
        dist=np.minimum(dist,np.linalg.norm(y,axis=1))
    dist[inside]=np.abs(np.sum(a[inside]*n[inside],axis=1))
    return dist
import hashlib
from datetime import datetime
import io
report=io.StringIO()
def log(*args):
    print(*args);print(*args,file=report)
log('应县木塔 · 第六版过檐机位的几何净距')
log('路径 SHA-256',hashlib.sha256((root.parent/'path.json').read_bytes()).hexdigest())
log('抽取网格 SHA-256',hashlib.sha256((root/'geometry.npz').read_bytes()).hexdigest())
log('以 A5 为参照，R4 高差 -4.15 × (1 - s) m，F5 高差 +3.82 × (1 - s) m。')
log('几何为按第四版原脚本提取的八面暗层、第四层屋面、第五层楼板。共 %d 个有效三角面。'%len(v))
log('对 path.json 逐帧计算相机中心与三角面的距离。帧间按位置和高差线性插值，分 16 个子段。')
log('排除与相机线段至少一条坐标轴上距离大于 1 m 的包围盒。剩下的三角面按点与三角最近距离求解。')
log('每子段以最近采样距离减去半段路程作为连续运动的保守净距下界。')
log('网格不含细微磨损、倒角等修饰器，也未纳入 R4/A5/F5 楼板以外的遮挡。')
log('只检查相机是否穿入构件，不判断构图或外物入镜。')
nsteps=16
for key,offset in [('A5',0),('R4',-4.15),('F5',3.82)]:
    v0=v[l==key];owner0=owner[l==key]
    mn=v0.min(axis=1);mx=v0.max(axis=1)
    for mode in ('in','out'):
        vals=[rec for k,rec in p.items() if k.startswith(mode)]
        for rec in vals:
            u=max(0,min(1,(rec['d']-49)/14))
            assert np.isclose(rec['s'],u*u*(3-2*u))
        def relative(rec):
            return np.array(rec['pose'][:3])-np.array([0,0,offset*(1-rec['s'])])
        nearest=1.;lower=1.;info='';ex=False
        for i,(a,b) in enumerate(zip(vals,vals[1:])):
            p0,p1=relative(a),relative(b)
            low=np.minimum(p0,p1)-1.;high=np.maximum(p0,p1)+1.
            if np.any(high<mn.min(axis=0)) or np.any(low>mx.max(axis=0)):continue
            near=(mn[:,0]<high[0])&(mx[:,0]>low[0])&(mn[:,1]<high[1])&(mx[:,1]>low[1])&(mn[:,2]<high[2])&(mx[:,2]>low[2])
            if not near.any():continue
            vs=v0[near];nms=owner0[near]
            step=np.linalg.norm(p1-p0)/nsteps
            for j in range(nsteps+1):
                frac=j/nsteps;pos=p0*(1-frac)+p1*frac
                d=pttri(vs-pos);idx=d.argmin();val=float(d[idx]);lower=min(lower,val-step/2)
                if val<nearest:
                    nearest=val;ex=True
                    info='%s %.4f 帧，%s'%(mode,i+frac,nms[idx])
        log('%s %s，共 %d 个机位，%s。线性路径净距下界 %.3f m。'%(key,mode,len(vals),('最近采样距离 %.3f m，%s'%(nearest,info)) if ex else '最近距离至少 1 m',lower))
        assert lower>.1
log('上述三组网格的进、出相机路径均未检出穿模。')
(root/'机位净距检查.txt').write_text(report.getvalue())
