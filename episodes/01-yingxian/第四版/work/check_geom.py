from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'code'))
from sequence import *
from plate import transform
names='F1 A2 F2 A3 F3 A4 F4 A5 F5'.split()
hs=[];overscan=[];margins=[]
for f in [*range(97,313),*range(673,751)]:
 v=clock(f);a=[lift(n,v) for n in names]
 assert all(x<=y for x,y in zip(a,a[1:]))
 for i in range(1,6):assert lift('F'+str(i),v)==lift('R'+str(i),v)
 hs.append(a[-1]);w=1080;h=1920
 p,q,t,b,c,d,g,m=transform(f,w,h)
 xy=[((p*x+q*y+t)/(1+g*x+m*y),(b*x+c*y+d)/(1+g*x+m*y)) for x in (0,w-1) for y in (0,h-1)]
 assert all(0<=x<3040 and 0<=y<4080 for x,y in xy)
 overscan.append(max(y for x,y in xy)/4-380)
 if f>=696:
  eye,tar,l=rig(f,a[-1]);z=65.77+a[-1]
  yp=960-45*l*tan(atan((z-eye[2])/198.55)-atan((tar[2]-eye[2])/198.55))
  margins.append(yp-(183+6+41))
assert hs[0]==hs[-1]==0 and abs(max(hs)-31.88)<.001
assert min(margins)>0
print('外景三维帧数',len(hs),'上移幅度',round(max(hs),3),'底片实际用到的最下行',round(max(overscan),3),'原始画幅高 540','落版塔刹与标题最小预计间距',round(min(margins),2),'px')
