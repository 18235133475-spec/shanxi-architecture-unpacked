from math import *
import bpy
from mathutils import Vector
from patina import Surface
from random import Random
import common as c, shots as s
def detail():
    # 间隙和收口用轻微形变，近摄时可辨棱上纤维。
    for i,(ob,d) in enumerate(c.hero_parts):
        rng=Random(i+600)
        pin=ob['部类']=='销'
        if ob['部类']=='斗':
            for poly in ob.data.polygons:
                if .04<abs(poly.normal.z)<.9997:poly.use_smooth=True
            for v in ob.data.vertices:
                x,y,z=v.co
                r=sin(42.*x+7.*i+z*18.3)+sin(59.*y+i*42.)
                v.co.y+=.00185*r
                v.co.x+=.00147*cos(53.*y+26.*z+i*48.1)
            if i:
                ob.rotation_euler.z+=rng.uniform(-.018,.018)
            for mod in ob.modifiers:
                if mod.type=='WEIGHTED_NORMAL':mod.keep_sharp=True
        if i in [3,6,9,10]:
            h=max(q.co.z for q in ob.data.vertices) if i in [3,6] else min(q.co.z for q in ob.data.vertices)
            for v in ob.data.vertices:
                x,y,z=v.co
                if abs(h-z)<.0001 and abs(abs(y)-.03375)<.0002 and .24<abs(x)<.36 and y<0:
                    v.co.y-=rng.uniform(.0018,.0036)
                    v.co.x+=.0019 if abs(x)>.3 else -.0025
        for m in ob.modifiers:
            if m.type=='DISPLACE':
                m.strength=.00165 if pin else rng.uniform(.0042,.0061)
                m.texture.noise_scale=.012 if pin else .022
                m.texture.noise_depth=3
            if m.type=='BEVEL':
                m.width*=1.42 if pin else 1.19
                m.segments=4
                m.use_clamp_overlap=not pin
            if m.type=='SUBSURF':m.render_levels=3 if i<11 else 2
        for v in ob.data.vertices:
            z=v.co.z
            if abs(z)<.002:continue
            x,y=v.co.x,v.co.y
            v.co.z+=sin(x*12.1+i+2.32*y)*.00085+sin(y*52.08+i*3.3)*.00054
    for key in ('close_dark','close_wood','close_light'):
        a=Surface(c.mats[key])
        p=a.node('NewGeometry').outputs['Pointiness']
        n=a.noise(a.pos,26.3,4)
        freq=a.noise(a.pos,195.,3.)
        fac=a.map(n,.28,.70,.54,1.04)
        col=a.mix(1.,a.original,fac,'MULTIPLY')
        color=a.mix(.20,col,(.106,.057,.033,1.),'OVERLAY')
        if key=='close_light':color=a.mix(1.,color,(.64,.58,.54,1.),'MULTIPLY')
        wear=a.math('MULTIPLY',a.map(p,.51,.67,0.,.39),a.map(n,.37,.65,.06,.91))
        col=a.mix(wear,color,(.312,.213,.155,1.))
        col=a.mix(1.,col,a.map(freq,.21,.79,.69,1.16),'MULTIPLY')
        a0=a.node('Attribute');a0.attribute_name='卯口收刀'
        v=a.node('VectorMath');v.operation='ABSOLUTE';a.L(a0.outputs['Vector'],v.inputs[0])
        sp=a.node('SeparateXYZ');a.L(v.outputs[0],sp.inputs[0])
        nx=a.math('SUBTRACT',sp.outputs[0],.04575)
        ny=a.math('SUBTRACT',sp.outputs[1],.03375)
        eps=a.math('MAXIMUM',a.math('MAXIMUM',nx,ny),sp.outputs[2])
        worn=a.math('ADD',eps,a.map(freq,.22,.74,-.0022,.0029))
        stain=a.map(worn,.00005,.0058,.93,.0)
        col=a.mix(stain,col,(.014,.005,.002,1.))
        a.bump(stain,.0025,.54,True)
        cap=a.node('Attribute');cap.attribute_name='横断面'
        q=a.node('ObjectInfo').outputs['Random']
        jitter=a.node('VectorMath');jitter.operation='ADD';a.L(a.pos,jitter.inputs[0]);a.L(q,jitter.inputs[1])
        ink=a.noise(jitter.outputs[0],15.6,6.3)
        tint=a.map(q,0.,1.,.60,1.16)
        stained=a.math('MULTIPLY',a.map(ink,.32,.69,.37,1.62),tint)
        col=a.mix(cap.outputs['Fac'],col,stained,'MULTIPLY')
        a.L(col,a.base)
        a.bump(freq,.00084,.26)
def macro(v,f):
    q=s.joint(v)
    if f<=600:
        t=(f-505)/95
        target=s.hero_base(v)+Vector((0,0,.665+.63*q))
        d=10.22+4.02*q
        th=radians(-6.7-1.8*t)
        return (target+Vector(s.orbit(48.9+11.3*t,d*cos(th),d*sin(th))),target,92.+34.*q),1.13,None
    t=(f-601)/71
    target=s.hero_base(min(312.,v))+Vector((.038,-.287,.354+.261*q))
    d=2.67+.51*easeJ(638,672,f)
    th=radians(21.3-17.3*t)
    return (target+Vector(s.orbit(30.6+11.2*t,d*cos(th),d*sin(th))),target,88.+20.*t),2.9,None
def easeJ(a,b,t):
    return s.ease(t,a,b)
