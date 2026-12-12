"""24fps camera tracks for the inserted dolly. Positions local to the highest hidden floor, in metres. Clock measured from the wide view."""
from pathlib import Path
import json,sys
import numpy as np, math
from scipy.interpolate import PchipInterpolator
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'第四版'/'code'))
from sequence import clock,lift,rig,ease
import timber
def path(outward=False):
    eye,tar,L=rig(312,lift('R5',clock(312)))
    X=eye[1]*198.55/195.3617;Y=-eye[0]*198.55/195.3617
    Z=eye[2]-lift('A5',clock(312))
    A=math.degrees(math.atan2(-X,-Y))
    P=math.degrees(math.atan2(tar[2]-eye[2],198.55))
    en,tg,l=timber.view(float(outward))
    u,v,w=[a-b for a,b in zip(tg,en)]
    Q=math.degrees(math.atan2(u,v));R=math.degrees(math.atan2(w,math.hypot(u,v)))
    sgn=1 if outward else -1
    # progression along the depth axis. A slower final pivot aligns the diagonal brace.
    pts=np.array([[0,X,Y,Z,A,P,L,0],
    [6,X*.87,-174.8,25.6,A*.98,P+.49,111.2,.045],
    [13,2.58,-118.8,31.96,-1.36,3.94,90.7,.28],
    [21,1.06,-62.,36.70,-1.36,4.75,70.2,.49],
    [27,.35+sgn*.47,-36.2,38.95,-1.12,4.53,52.8,.72],
    [33,sgn*.78,-22.35,40.16,-.72,3.9,37.68,.90],
    [39,sgn*.89,-14.47,40.85,-.40,2.2,25.52,.969],
    [44,sgn*.91,-11.14,41.08,.0,1.38,18.15,1.],
    [47,sgn*.91,-9.985,41.13,1.2,1.6,15.5,1.],
    [49,sgn*.91,-9.399,41.14,4.7,2.7,15.2,1.],
    [52,sgn*.91,-8.677,41.14,16.,4.5,15.9,1.],
    [57,sgn*.9,-7.91,41.11,47.,6.4,18.9,1.],
    [62,(-.944 if not outward else .70),-7.445,41.07 if not outward else 41.195,83.,7.55,24.1,1.],
    [68,(-1.014 if not outward else .47),-7.237 if not outward else -7.06,41.028 if not outward else 41.297,Q-3.6,R-.05,l-1.45,1.],
    [72,*en,Q,R,l,1.]])
    fit=PchipInterpolator(pts[:,0],pts[:,1:])
    tracks={}
    for j in range(49 if outward else 73):
        a=(48-j)*1.5 if outward else j
        x,y,z,yaw,pitch,ln,k=map(float,fit(a))
        # The incoming source camera is already 1.16x cropped. Gradually take up this crop in the lens.
        zoom=1.16 if outward else 1.161
        scale=1+(zoom-1)*(1-ease(0,37,a))
        # A positive shift_y places the centre of the composition lower in the image.
        shifty=(960-(125 if outward else 80))*(1-1/scale)/1080
        pose=[x,y,z,yaw,pitch,ln*scale,shifty,-.0049*L/95.30931*(1-ease(0,29,a)),.0086*(1-ease(0,35,a))]
        sf=ease(49,63,a)
        tracks[('out' if outward else 'in')+f'{j:03}']={'s':sf,'d':a,'pose':pose,'side':outward}
    return tracks
if __name__=='__main__':
    t={**path(),**path(True)}
    (root/'work/path.json').write_text(json.dumps(t,indent=1))
    for f in ['in000','in028','in048','in072','out000']:print(f,t[f])
