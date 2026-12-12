"""独立几何检查。python3 check_dg.py pillar 0.003。不调用 Blender，需 NumPy。
逐件把四边形三角化，沿 Z 对规则射线格取实体上下界。
只适合 dg.py 内各竖直线与每件木料相交至多一个区间的几何体。
检查原始网格，不含倒角，窄于采样间隔的错位不一定能发现。
"""
import sys
import numpy as np
import dg

def columns(p,step):
    a,b,c=p['euler']
    verts=np.array(p['verts'])
    if b: verts=verts[:,[2,1,0]]*[-1,1,1]
    if c: verts=verts[:,[1,0,2]]*[-1,1,1]
    verts+=p['xyz']
    verts[:,:2]/=step
    verts[:,:2]+=[.29317,.58481]
    i,j=np.floor(verts[:,:2].min(axis=0)).astype(int)
    u,v=np.ceil(verts[:,:2].max(axis=0)).astype(int)+1
    low=np.full((u-i,v-j),np.inf)
    high=np.full((u-i,v-j),-np.inf)
    for f in p['faces']:
        for m,n,o in ([f[0],f[1],f[2]],[f[0],f[2],f[3]]):
            fac=verts[[m,n,o]]
            x,y,z=fac[0]
            ax,ay,az=fac[1]-fac[0]
            bx,by,bz=fac[2]-fac[0]
            det=ax*by-ay*bx
            if abs(det)<1e-10: continue
            i0,j0=np.ceil(fac[:,:2].min(axis=0)).astype(int)
            i1,j1=np.floor(fac[:,:2].max(axis=0)).astype(int)+1
            if i0>=i1 or j0>=j1: continue
            xx,yy=np.ogrid[i0:i1,j0:j1]
            a=((xx-x)*by-(yy-y)*bx)/det
            b=((yy-y)*ax-(xx-x)*ay)/det
            mask=(a>=-1e-9)&(b>=-1e-9)&(a+b<=1+1e-9)
            val=z+az*a+bz*b
            region=np.s_[i0-i:i1-i,j0-j:j1-j]
            np.minimum(low[region],val,out=low[region],where=mask)
            np.maximum(high[region],val,out=high[region],where=mask)
    return (i,j,u,v,low,high,p['delta'][2],p['name'])

def inspect(kind,step=.003,fine=True):
    heights=[columns(p,step) for p in dg.pieces(kind,fine)]
    bad=0
    for k,(i,j,u,v,lo,hi,d,na) in enumerate(heights):
        for ii,jj,uu,vv,low,high,dd,nb in heights[k+1:]:
            left,front=max(i,ii),max(j,jj)
            right,back=min(u,uu),min(v,vv)
            if right<=left or back<=front: continue
            a=np.s_[left-i:right-i,front-j:back-j]
            b=np.s_[left-ii:right-ii,front-jj:back-jj]
            # A 的顶始终低于 B 的底，或 B 的顶始终低于 A 的底。
            # 对共同的线性位移系数 t∈[0,1]，各列上下界差的极值一定在端点。
            g=hi[a]-low[b]+max(d-dd,0)
            h=high[b]-lo[a]+max(dd-d,0)
            worst=np.minimum(g,h)
            if worst.max()>1e-6:
                bad+=1
                x,y=np.unravel_index(worst.argmax(),worst.shape)
                print(na,nb,'穿入/次序异常：%.2f mm'%(worst.max()*1000),
                      round((x+left)*step,4),round((y+front)*step,4))
    print(kind,'近景' if fine else '远景',len(heights),'件',step*1000,'mm',bad,'对疑点')
    return bad
if __name__=='__main__':
    what=sys.argv[1] if len(sys.argv)>1 else 'all'
    step=float(sys.argv[2]) if len(sys.argv)>2 else .003
    sys.exit(bool(sum(inspect(k,step,f) for k in (dg.SEAT if what=='all' else (what,)) for f in (True,False))))
