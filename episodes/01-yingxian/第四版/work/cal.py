from scipy.optimize import least_squares
import numpy as np
def project(p,k):
    d,zc,fx,alpha,x0,y0,theta=k
    ca,sa=np.cos(alpha),np.sin(alpha)
    u,v,z=p.T
    x=u*ca+v*sa
    dep=d-u*sa+v*ca
    y=z-zc
    ct,st=np.cos(theta),np.sin(theta)
    return np.array([x0+fx*x/(ct*dep+st*y),y0-fx*(ct*y-st*dep)/(ct*dep+st*y)]).T
def data():
    p=[];z=[]
    for n,(r,h,lx,ly,rx,ry,sx,sy,tx,ty) in enumerate([
        (18,9.72,392,430,615,429,464,448,557,448),(14.9,14.464,401,399,603,398,469,414,551,414),
        (14.25,23.28,404,345,600,346,470,355,547,355),(13.75,32.041,412,290,593,290,472,296,543,296),
        (12.8,40.323,420,239,589,239,474,241,542,241),(12.25,48.16,426,192,584,192,475,191,538,191)]):
        k=r*.414214
        p.extend([(-r,-k,h),(r,-k,h),(-k,-r,h),(k,-r,h)])
        z.extend([(lx,ly),(rx,ry),(sx,sy),(tx,ty)])
    p.extend([(0,0,65.77),(0,0,53.17),(0,-13,3.6)])
    z.extend([(507,84),(505,156),(512,481)])
    return np.array(p),np.array(z)
p,z=data()
def cost(k):
    return np.r_[(project(p,k)-z).ravel(),(k[4]-505)/2,(k[5]-270)/3,(k[1]-40)/5]
k=least_squares(cost,[106,41,640,-.03,505,270,-.066]).x
print(k, 'lens',k[2]*24/303.75, 'az',k[3]*180/np.pi, 'target', k[1]+k[0]*np.tan(k[-1]))
print((project(p,k)-z).round().astype(int).T)
