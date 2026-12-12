from six import *
sys.path.insert(0,str(BASE/'code'))
import cinema as cin
from plate import aerial
from PIL import ImageFilter
track=json.loads((WORK/'path.json').read_text())
OUT=(1080,1920)
@lru_cache(1)
def late():
    # Real aerial plate, title room retained above the finial.
    return aerial(False)[0]
def finalview(t):
    pic=late()
    p=1-(1-min(1,max(0,(t-74.5)/3.5)))**3
    width=1316+60*p
    midx=1535+3*p
    low=3641+36*p
    box=(midx-width/2,low-width*16/9,midx+width/2,low)
    out=pic.resize(OUT,Image.Resampling.LANCZOS,box)
    out=cin.color(out,96)
    return out
def mix(a,b,u):
    if u<=0:return a
    if u>=1:return b
    return Image.blend(a,b,u)
def glow(im,v):
    if v<=0:return im
    o=im.resize((216,384),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(3.5))
    o=o.point([int(min(255,max(0,(x-43))*v*c)) for c in (1.,.81,.56) for x in range(256)]).resize(im.size,Image.Resampling.BILINEAR)
    return ImageChops.screen(im,o)
def lightblur(im,r):
    if r<.6:return im
    return im.filter(ImageFilter.GaussianBlur(r))

import projection as proj
from math import sin,cos,atan,radians
from sequence import lift,clock
from plate import source
from cove import expose
@lru_cache(1)
def skyline():
    return aerial(True)[0].filter(ImageFilter.GaussianBlur(1.1))
def horizon(spec):
    # same plate as the earlier full view, projected at the changing tilt
    x,y,z,az,pitch,lens,shift,dx,roll=spec['pose'];q=spec['d']
    factor=ease(14,52,q)
    cx=502.76166-120-23.05+(az+1.0542867)*.7
    cy=268.787407+380
    F=lens*1080/24;fox=1206.258
    a=radians(pitch)+.0803363982
    ms=sin(a);mc=cos(a)
    center=960+shift*1080
    z0=mc-ms*center/F
    b0=mc*(-center/F)-ms
    tr=tuple(4*k/z0 for k in (fox/F,cx*ms/F,cx*z0-fox*540/F,0,(cy*ms+fox*mc)/F,cy*z0+fox*b0))+(0,ms/F/z0)
    result=skyline().transform(OUT,Image.Transform.PERSPECTIVE,tr,Image.Resampling.BILINEAR,fillcolor=(188,205,219))
    if factor>0:
        result=result.resize((180,320),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(2*factor)).resize(OUT,Image.Resampling.BILINEAR)
        result=mix(result,Image.new('RGB',OUT,(203,216,229)),factor)
    return result
def facing(img,alpha,spec):
    x,y,z,az,pitch,lens,sh,dx,roll=spec['pose'];d=spec['d']
    Z=z+28.055;theta=radians(pitch);yaw=radians(az);fy=lens*45.
    rad=radians(1.20386)
    al=np.asarray(alpha);a=np.array(img);tex=proj.texture(source)
    for k,rows in proj.geometry():
        if abs(k)<3 and d>13:continue
        height=lift(('F' if k>0 else 'A')+str(abs(k)),clock(312))
        l=[]
        for X,R,Y,U,V,wt,edge in rows:
            X1=X*cos(rad)-R*sin(rad)-x
            Y1=-R*cos(rad)-X*sin(rad)-y
            off=X1*cos(yaw)-Y1*sin(yaw)
            distance=Y1*cos(yaw)+X1*sin(yaw)
            h=Y+50.86365+height-Z
            depth=distance*cos(theta)+h*sin(theta)
            up=h*cos(theta)-distance*sin(theta)
            u=540-1080*dx+fy*(off*cos(roll)+up*sin(roll))/max(1,depth)
            v=960+1080*sh-fy*(up*cos(roll)-off*sin(roll))/max(1,depth)
            l.append((u,v,depth,U,V,wt,edge))
        p=np.array(l)
        blend=.952*(1-ease(10,31,d))
        if k<0:blend*=.13
        for j in range(0,len(p)-4,4):
            for i in range(j,j+3):
                proj.render_tri(a,tex,al,p[i],p[i+1],p[i+5],blend)
                proj.render_tri(a,tex,al,p[i],p[i+5],p[i+4],blend)
    return Image.fromarray(a)
@lru_cache(128)
def lut(bright,warm,shadows):
    return [int(np.clip(round((x/255.)**bright * (246.-shadows)*(1.+warm*g)+shadows),0,255)) for g in (1,0,-1) for x in range(256)]
def combine(name):
    spec=track[name];d=spec['d']
    src=Image.open(WORK/'flight'/(name+'.png')).convert('RGBA')
    rgb=src.convert('RGB').resize(OUT,Image.Resampling.LANCZOS)
    alpha=src.getchannel('A').resize(OUT,Image.Resampling.BILINEAR)
    if d<31:rgb=facing(rgb,alpha,spec)
    if d<63 and alpha.getextrema()[0]<253:
        ret=horizon(spec)
        ret.paste(rgb,mask=alpha);rgb=ret
    ext=1-ease(34,53,d);mid=ease(37,58,d)*(1-ease(60,70,d))
    w=ease(59,72,d)
    if w>0:
        lit=expose(rgb,420 if name.startswith('out') else 313)
        rgb=mix(rgb,lit,w)
    rgb=rgb.point(lut(.985-.10*ext-.14*mid,.018*ext-.025*(1-ext),6+4*mid))
    rgb=cin.color(rgb,313-1 if d<10 else 421 if d<50 else 520)
    if d>=50:rgb=rgb.point(lut(1-.13*mid,.0,3))
    if d>41 and d<68:
        rgb=glow(rgb,.22*ease(41,48,d)*(1-ease(58,68,d)))
    return rgb
def passage(i,p):
    out=i>=900
    j=(i-900) if out else (i-636)
    name=('out' if out else 'in')+f'{j:03}'
    if j==0:return p.get(827 if out else 635)
    d=track[name]['d']
    v=combine(name)
    if d<6.7:
        original=p.get(828 if out else 635)
        # Match the vanishing point and the two upper eaves, correcting the old lens shift.
        dy,k=([(0,0),(-3,.004),(22,.011),(55,.019),(92,.034)] if out else [(0,0),(-10,.002),(4,.006),(22,.010),(43,.014),(66,.018),(91,.035)])[round(d/1.5 if out else d)]
        off=max(0,dy-round(949*k))+1
        backdrop=Image.new('RGB',(1080,1920+off))
        backdrop.paste(original,(0,off));backdrop.paste(original.crop((0,0,1080,2)).resize((1080,off)),(0,0))
        w=1080/(1+k);h=w*16/9;top=max(0,min(off+1920-h,off+960-(960+dy)/(1+k)))
        orig=backdrop.resize(OUT,Image.Resampling.BICUBIC,((1080-w)/2,top,540+w/2,top+h))
        v=mix(orig,v,ease(0,6.7,d))
    if d>65.5:
        end=p.get(827 if out else 636)
        v=mix(v,end,ease(65.5,72,d))
    if 36<d<68:
        r=(1.5+2.2*math.exp(-((d-58)/6.2)**2))*ease(36,48,d)*(1-ease(60,68,d))*(1.4 if out else 1.)
        v=lightblur(v,r)
    # Compensate smoothly for the bright opening behind the brace as we rotate into shade.
    ramps={691:[56,51,47,43,40,39,41,44,46,47,46,44,41,38,36,34.5,33.7],
           901:[29,31,34,37,40,42,43,41,40,42,46,51,56,59]}
    for start,ramp in ramps.items():
        if 0<=i-start<len(ramp):
            m=np.mean(np.asarray(v.convert('L').resize((64,120),Image.Resampling.BOX)))
            gain=min(1.36,max(.60,ramp[i-start]/max(1,m)))
            v=v.point([min(255,round(u*gain)) for u in range(256)]*3)
    return v

# shoulder-supported transitions. Dissolves last at most 8 frames except the final title.
links=[(60,4,4,540,578,1.045),(1032,5,5,543,398,1.125),(1332,5,6,443,1065,1.165),(1548,5,6,531,1023,1.122),(1608,5,5,540,718,1.084),(1716,4,4,529,880,1.059)]
def grade(i,p):
    t=i/24
    if 636<=i<708 or 900<=i<948:return passage(i,p)
    if i>=1788:
        end=finalview(t)
        if i>=1812:return end
        old=p.get(min(1679,i-120))
        k=ease(1788,1812,i)
        a=math.sin(k*math.pi)**2
        x=mix(lightblur(old,7*a),lightblur(end,4*a),k)
        return glow(x,.45*a)
    s=i-(120 if i>=948 else 72 if i>=708 else 0)
    for cut,r,l,x,y,z in links:
        if not cut-r<=i<cut+l:continue
        pos=cut-(120 if cut>948 else 0)
        fraction=ease(cut-r,cut+l,i)
        left=p.get(min(s,pos-1));right=p.get(max(s,pos))
        b=math.sin(fraction*math.pi)
        # Camera approach or recoil ends with a short interval of defocus at the cut.
        m=1+(z-1)*fraction;u=1+(z-1)*(1-fraction)
        if cut in (1548,1608):m=1;u=1+2*(u-1)
        left=crop(left,m,x,y);right=crop(right,u,540,932)
        im=mix(left,right,ease(.16,.84,fraction))
        return glow(lightblur(im,b*b*(11 if cut in (1032,1332,1548) else 6)),b*b*.16)
    return p.get(s)
