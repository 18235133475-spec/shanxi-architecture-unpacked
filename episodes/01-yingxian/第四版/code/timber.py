"""暗层近景。A5 南面上口木材的风化程度和榫肩形状是视觉示意，非实测。"""
from math import sin, cos, pi, sqrt, exp
from random import Random

def _ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)

def view(t):
    """9:16, horizontal 24 mm gate. 斜撑由中段引到柱头。"""
    s=.55*t+.45*_ease(t)
    eye=(-.985+1.375*s,-7.18-.11*sin(pi*s)+.22*s,41.025+.307*s)
    tgt=(1.742,-8.28-.874*s,41.437+.342*s)
    return eye,tgt,32.+4.2*s

def focus(t):
    """焦距以外的焦平面距离，米。推荐光圈 f/2.5。"""
    e,p,l=view(t)
    d=[a-b for a,b in zip(p,e)]
    a=_ease((t-.18)/.66)
    q=(1.742,-8.26-1.067*a,41.388+.536*a)
    return sum(x*(y-z) for x,y,z in zip(d,q,e))/sqrt(sum(x*x for x in d))

def _material(base,name,attr=False):
    from finish import tree
    m=base.copy()
    m.name=name
    nt=m.node_tree
    N,L=tree(nt)
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Specular IOR Level'].default_value=.207
    socket=p.inputs['Base Color']
    color=socket.links[0].from_socket
    # 扫描纹理仍沿木件原轴。加一层哑光积尘和大尺度的深色氧化痕。
    coord=N('TexCoord',-1660,1830)
    n=N('TexNoise',-1380,1810,Scale=3.15,Detail=4.4,Roughness=.655)
    L(coord.outputs['Object'],n.inputs[0])
    v=N('MapRange',-1085,1790)
    v.interpolation_type='SMOOTHSTEP'
    for j,a in enumerate((.235,.69,.45,1.08) if attr else (.25,.68,.62,1.05)):
        v.inputs[j+1].default_value=a
    L(n.outputs[0],v.inputs[0])
    k=N('VectorMath',-750,1770);k.operation='MULTIPLY'
    L(v.outputs[0],k.inputs[0]);L(color,k.inputs[1])
    if attr:
        a=N('Attribute',-787,1473);a.attribute_name='积垢'
        r=N('VectorMath',-466,1568);r.operation='MULTIPLY'
        L(a.outputs['Fac'],r.inputs[1]);L(k.outputs[0],r.inputs[0]);k=r
    # 仅近景这三件木头使用短程遮蔽，范围 55 mm。
    ao=N('AmbientOcclusion',-257,1826,Distance=.055)
    ao.samples=3
    z=N('MixRGB',268,665);z.blend_type='MULTIPLY'
    z.inputs[0].default_value=.56;L(k.outputs[0],z.inputs[1]);L(ao.outputs[0],z.inputs[2])
    L(z.outputs[0],socket)
    return m

def _geometry(r,ri,x,lo,top):
    # 先按横截面做出略有起伏的四条倒棱，再沿纤维切出断续、深浅不同的干缩缝。
    rand=Random(462)
    a=ri+.364
    b=r-.177
    base=lo-.063
    m=(top+.055-base)/(r-.047-a)
    scale=sqrt(1+m*m)
    verts=[];faces=[];uv=[];shade=[]
    ns=191
    for i in range(ns+1):
        s=i/ns
        d=s*(b-a)
        bend=.0033*sin(3.8*s)+.0011*sin(15.3*s)
        h=.0995+.00185*sin(7.3*d)+.00029*rand.uniform(-1,1)
        w=.0835+.0012*cos(8.6*d+.85)+.00028*rand.uniform(-1,1)
        u=.0048+.00168*sin(16*d)+rand.uniform(-.0007,.0007)
        v=.0042+.00183*sin(9*d+.64)+rand.uniform(-.001,.001)
        # 下缘数处木纤维崩口，宽度约 4–12 mm。
        for center,size,span in ((.551,.006,.069),(1.731,.0031,.076),(2.496,.008,.04),(3.244,.005,.095)):
            v+=size*exp(-((d-center)/span)**2)
        section=[(-w+v,-h,.89),(w-u,-h,.88),(w,-h+u,.87),(w,h-u,.87),
                 (w-u,h,.91),(-w+u,h,1.),(-w+.22*u,h-.46*u,.95),(-w,h-u,.93)]
        for j,(offset,start,end,radius) in enumerate(((.062,.221,2.18,.0018),(.032,2.365,3.73,.0026),
                                                     (-.014,1.232,3.045,.00135),(-.052,.51,1.74,.0026),
                                                     (-.071,2.82,3.84,.0014))):
            line=offset+.0032*sin(5.3*d+j)+.0019*sin(21.3*d+j*4)+.00084*cos(17.55*d-2*j)+rand.uniform(-.00034,.00034)
            q=_ease((d-start)/.24)*_ease((end-d)/.3)
            width=.00011+q*(.61+.39*sin(19.6*d+2*j))*radius*(.82+.147*sin(d*29.+j)+rand.uniform(-.16,.22))
            depth=1.87*width*q
            section.extend(((-w,line+width,.91),(-w+depth,line-.12*width,.91-.81*q),(-w,line-width,.91)))
        section.extend(((-w,-h+v,.93),(-w+.25*v,-h+.5*v,.96)))
        nc=len(section)
        for xx,yy,k in section:
            # 上端过渡成竖直肩口，抵住柱前托木。末段藏入槽内。
            depth=a+d-m*yy/scale*(1.-_ease((d-3.08)/.382))
            z=base+(depth-a)*m+yy*scale+bend
            # 斜撑入槽前保留原下皮坡度，上皮按横托下口削肩。
            if depth>r-.317:
                z=min(z,top+.065+.017*yy)
            dst=r-.302-depth
            stain=(.35+.65*_ease((dst+.024)/.129))*(.83+.17*_ease((dst+.04)/.37))
            verts.append((x+xx+.0027*sin(d*1.26),-depth,z))
            shade.append(k*stain)
            uv.append((xx,yy,(depth-a)*scale+m*yy))
        if i:
            for j in range(nc):
                p=(i-1)*nc+j;q=(i-1)*nc+(j+1)%nc
                faces.append((p,q,q+nc,p+nc))
    faces.extend((tuple(reversed(range(nc))),tuple(range(ns*nc,(ns+1)*nc))))
    return verts,faces,uv,shade

def _seat(c,r,ri,x,lo,top):
    """把柱前木件做成开槽的承托，槽底沿斜撑下皮收坡。"""
    b=c.Batch('南面右柱 · 斜撑托口和梁下承木','A5')
    a=ri+.364
    m=(top+.055-(lo-.063))/(r-.047-a)
    def prism(front,back,section):
        p=section(front);q=section(back)
        n=len(p)
        # 前端面法线 +Y。这里的截面按图面 X/Z 逆时针给出。
        v=[(x+u,-d,top+z) for d,P in ((front,p),(back,q)) for u,z in P]
        f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        b.mesh(v,f,'wood',(1,0,0))
    def cheek(d):
        floor=.055+(d-r+.047)*m-.0995*sqrt(1+m*m)-.001
        return [(-.14,-.228),(.14,-.228),(.14,.068),(.086,.068),(.086,floor),
                (-.086,floor),(-.086,.068),(-.14,.068)]
    def saddle(d):
        return [(-.206,.068),(.206,.068),(.223,.089),(.223,.195),(.129,.195),
                (.129,.164),(-.129,.164),(-.129,.195),(-.223,.195),(-.223,.089)]
    prism(r-.302,r-.133,cheek)
    prism(r-.369,r-.133,saddle)
    # 梁底落在槽底。普拍枋比下方阑额多出 94 mm，梁头相应出肩。
    # 梁端让开彩画细木线，下皮在阑额前收口。
    side=[(ri+.038,.164),(r-.130,.164),(r-.130,.244),
          (r-.219,.244),(r-.219,.340),(ri+.038,.340)]
    v=[(x+u,-d,top+z) for u in (.128,-.128) for d,z in side]
    f=[tuple(reversed(range(6))),tuple(range(6,12))]
    f.extend((i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6))
    b.mesh(v,f,'wood',(0,1,0))
    o=b.finish()[0]
    o.data.materials[0]=_material(c.mats['wood'],'暗层 · 带肩承木')
    mod=o.modifiers.new('木口磨钝','BEVEL')
    mod.width=.0084;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.47
    mod.harden_normals=True
    import bpy
    for uv in o.data.uv_layers.active.data:
        a,z=uv.uv
        uv.uv=(a+.051*sin(z*1.42)+.005*sin(9.8*z),z*.534+.057*cos(z*2.09))
    sub=o.modifiers.new('木口起伏','SUBSURF');sub.subdivision_type='SIMPLE';sub.render_levels=4;sub.levels=1
    t=bpy.data.textures.new('梁面损耗','CLOUDS');t.noise_scale=.041;t.noise_depth=2
    d=o.modifiers.new('棱边局部破损','DISPLACE');d.texture=t;d.strength=.0067
    o.modifiers.new('大面保持' ,'WEIGHTED_NORMAL').keep_sharp=True

def _brace(sc,c,radial):
    import bpy,bmesh,frame
    q=c.levels[5];prev=c.levels[4]
    r=q['r'];ri=q['inner'];x=q['m']/2
    lo=prev['z1']+frame.SOCKETS[4][0]+.5775;top=prev['zt']-.376
    # 同网格的其他七面不改，只替换朝向镜头的这一支。
    radial.data=radial.data.copy()
    me=radial.data
    bm=bmesh.new();bm.from_mesh(me)
    # 右斜撑、柱前两块托木、上横梁各 8 点，其他构件维持原样。
    old=[v for v in bm.verts if abs(v.co.x-x)<.25]
    assert len(old)==32,('A5 径向撑架端点不符',len(old))
    bmesh.ops.delete(bm,geom=old,context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    _seat(c,r,ri,x,lo,top)
    verts,faces,coords,shade=_geometry(r,ri,x,lo,top)
    mesh=bpy.data.meshes.new('南面右撑 · 随纹收棱')
    mesh.from_pydata(verts,[],faces);mesh.update()
    mesh.materials.append(_material(c.mats['wood'],'暗层 · 斜撑风化',True))
    uv=mesh.uv_layers.new(name='锯面')
    buf=[0.]*(2*len(mesh.loops))
    for p in mesh.polygons:
        # 转角处可见横面和纵面分区，裂边及裂谷共用连续的 UV。
        axis=1 if abs(p.normal.x)>.42 else 0
        for j in p.loop_indices:
            u=coords[mesh.loops[j].vertex_index]
            buf[2*j]=.558+1.075*u[axis]
            buf[2*j+1]=.077+.544*u[2]
    uv.data.foreach_set('uv',buf)
    mesh.attributes.new('积垢','FLOAT','POINT').data.foreach_set('value',shade)
    end=[0.]*(len(faces)-2)+[1.,1.]
    mesh.attributes.new('横断面','FLOAT','FACE').data.foreach_set('value',end)
    c.ob('A5 南面 · 右斜撑',mesh,c.cols['A5'],c.groups['A5'])

def _post(o,c):
    # 按弧长展开圆柱，避免原有的四向木纹接缝。
    o.data=o.data.copy()
    me=o.data
    me.materials[0]=_material(c.mats['wood'],'暗层 · 南面右平柱')
    for v in me.vertices:
        j=v.index%32
        ang=j*pi/16
        z=v.co.z
        r=1.+.006*cos(3*ang+z)+.0025*sin(11*ang-z*1.8)
        v.co.x=v.co.x*r+.0028*z
        v.co.y=v.co.y*r+.0017*sin(2.5*z)
    buf=[0.]*(len(me.loops)*2)
    for p in me.polygons:
        for i in p.loop_indices:
            v=me.vertices[me.loops[i].vertex_index]
            j=v.index%32
            if p.index<2:
                u,w=v.co.x,v.co.y
            else:
                p.use_smooth=True
                if j==0 and (p.index-2)%32==31:j=32
                u,w=.122+j*pi/16*.202,v.co.z*.483
            buf[2*i]=u;buf[2*i+1]=w
    me.uv_layers.active.data.foreach_set('uv',buf)
    me.update()

def _dust(c):
    import bpy
    # 少数被侧光扫到的浮尘。只对摄影机可见，不参与间接光或阴影。
    m=bpy.data.materials.new('暗层 · 飘尘')
    m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    from finish import tree
    N,L=tree(nt)
    e=N('Emission',0,0,Color=(.89,.77,.58,1.),Strength=.36)
    L(e.outputs[0],N('OutputMaterial',210,0).inputs[0])
    m.cycles.emission_sampling='NONE'
    rnd=Random(391)
    for j,(x,y,z) in enumerate(((1.12,-8.85,41.73),(1.35,-8.99,41.81),(.36,-7.84,41.63),
                                 (.93,-7.76,41.14),(1.39,-9.12,41.4),(.84,-8.12,41.22))):
        a=rnd.uniform(.00063,.00134)
        me=bpy.data.meshes.new('浮尘')
        me.from_pydata([(a,0,0),(0,a,0),(-a,0,0),(0,-a,0),(0,0,a),(0,0,-a)],[],
                       [(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)])
        me.materials.append(m)
        o=c.ob('一线斜光 · 尘',me,c.cols['stage'])
        o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False
        for f in (190,191,207,224,240,241):
            t=(f-191)/49
            o.location=(x+.087*t+.015*sin(5*t+j),y+.042*sin(3.5*t+j),z-.043*t+.023*sin(3.4*t+j))
            o.keyframe_insert(data_path='location',frame=f)
            o.hide_render=f<191 or f>240
            o.keyframe_insert(data_path='hide_render',frame=f)

def apply(sc):
    import common as c
    if sc.objects.get('A5 南面 · 右斜撑'):return
    radial=sc.objects['A5 径向撑架 · 南']
    post=sc.objects['A5 平坐短柱 · 外槽 右平柱 · 南']
    _brace(sc,c,radial)
    _post(post,c)
    _dust(c)
    from mathutils import Vector
    # 灯面不能穿过构件。让整段梁、斜撑和柱头都落在发光半空间内，
    # 同时给上层铺作留少量偏冷的反射，和下方较暖的木面分开。
    def light(o,eye,axis,power,size,col):
        o.location=eye
        o.rotation_euler=Vector(axis).to_track_quat('-Z','Y').to_euler()
        o.data.color=col
        o.data.size=size
        for f,w in ((190,0.),(191,power),(240,power),(241,0.)):
            o.data.energy=w
            o.data.keyframe_insert(data_path='energy',frame=f)
    for o in sc.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith('暗层后槽天光'):
            light(o,(.82,-6.95,41.29),(3.8,-.85,.51),36.,2.56,(.71,.83,1.))
        if o.name.startswith('暗层内槽墙面漫射'):
            light(o,(4.26,-4.31,41.1),(-.66,-3.12,.26),25.,2.08,(1.,.84,.69))
        if o.name.startswith('窗沿散射'):
            light(o,(.21,-7.76,41.09),(1.8,-1.39,1.17),11.,1.9,(.76,.85,1.))
        if o.name.startswith('斜撑侧窗散光'):
            light(o,(.08,-8.15,41.67),(1.,.74,-.17),39.,1.89,(1.,.875,.725))
            o.data.size_y=1.25
