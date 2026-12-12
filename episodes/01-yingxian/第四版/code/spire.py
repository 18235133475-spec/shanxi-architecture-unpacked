"""佛宫寺释迦塔｜五层攒尖屋顶以上的砖座、铁刹及曳链。

建模边界
    米制，Z 轴竖直，南面沿 −Y。留在五层屋面组内，拆分时整组平移。
    保留第 2 表的竖向分段。下端在屋面内收边处生根，砖座上口 56.25，
    至刹顶 65.77。按正立面轮廓估计分件直径、标高与装饰，未采纳
    另一种总高或复原尺。旋转中心规则化，未表现现实的倾斜与维修件。
    八个方向的拉链由悬链线生成。截面沿弧线交替压扁，以避免远景闪烁。
    环节数、直径、锚耳和弧垂是视图近似，不用于受力计算或维修落样。
    仰莲瓣数、砖缝、圆光转向和仰月侧影是复原性简化，保留五重相轮，
    不将通体涂金。塔尖不另加现代避雷设施。
资料、用途与权利
    Shi et al. Buildings 14 (2024) 1472，图2、图7及表2，CC BY 4.0。
    https://doi.org/10.3390/buildings14051472 。高，决定标高及外轮廓参考。
    香港古物咨询委员会 AAB/43/2005-06 报告 PDF 第25页图6，立剖校核，
    中高，原出处保留版权。https://www.aab.gov.hk/filemanager/aab/common/122meeting/AAB_43_2005-06_en.pdf#page=25
    中国国家地理网2016 年 6 月，铁刹与仰莲、覆钵、相轮、圆光、宝珠识别。
    https://www.dili360.com/ch/mag/detail/576.htm 。中，权利保留。
    https://zh.wikipedia.org/wiki/應縣木塔#塔刹 。二级线索，CC BY-SA，
    与立剖和照片互核五重相轮及八链，未作尺度来源。
    Charlie fong，2019-09-28，CC BY-SA 4.0，俯视图核验链向和座形。
    https://commons.wikimedia.org/wiki/File:Pagoda_of_Fogong_Temple_from_the_Top.jpg
    https://www.sohu.com/a/576560214_121124780 立面实景照片供侧影比照。
    摄影图只作观察，透视图不定尺寸。无第三方网格、图像贴图或代码。
"""
from math import sin, cos, pi, asinh, cosh, sinh, sqrt

P = pi/8
Z_5, Z_RIDGE, Z_BASE, Z_TOP = 53.17, 54.34, 56.25, 65.77
Z_TIE = 62.39

def _lathe(profile,n=32,octagon=False):
    # (z,r) 从底往上。八角时传入边心距，其他情形用外半径。
    v=[]; f=[]
    for j,(z,r) in enumerate(profile):
        for k in range(n):
            ang=2*pi*k/n+(P if octagon else 0)
            R=r/cos(P) if octagon else r
            v.append((R*cos(ang),R*sin(ang),z))
            a=j*n+k; b=j*n+((k+1)%n)
            if j: f.append((a-n,b-n,b,a))
    f.extend((tuple(reversed(range(n))), tuple(range(len(v)-n,len(v)))))
    return v,f

def _loft(loop_list, cyclic=False):
    v=[]; f=[]; n=len(loop_list[0])
    for j,ring in enumerate(loop_list):
        v.extend(ring)
        if j or cyclic:
            c=(j-1)%len(loop_list)
            for k in range(n):
                b=(k+1)%n
                f.append((c*n+k,c*n+b,j*n+b,j*n+k))
    if not cyclic:
        f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    return v,f

def _join(parts):
    vs=[]; fs=[]
    for v,f in parts:
        i=len(vs); vs.extend(v)
        fs.extend(tuple(i+x for x in q) for q in f)
    return vs,fs

def _petal():
    rings=[]
    for z,r,w,d in [(56.32,.72,.080,.045),(56.42,.826,.147,.069),
                    (56.57,.977,.188,.085),(56.78,1.079,.203,.08),
                    (56.94,1.115,.134,.056),(57.09,1.17,.009,.008)]:
        rings.append([(r+d*cos(k*2*pi/8)-.038*sin(k*2*pi/8)**2,
                       w*sin(k*2*pi/8),z) for k in range(8)])
    return _loft(rings)

def _arc(r,zc,wire,a0,a1,n,closed,along_y=False):
    rings=[]
    for k in range(n+int(not closed)):
        a=a0+(a1-a0)*k/n
        d=wire if closed else wire*(.13+.87*sin(pi*k/n)**.53)
        ring=[]
        for j in range(8):
            t=j*pi/4
            R=r+d*cos(t)
            x,y,z=R*sin(a),d*sin(t),zc-R*cos(a)
            ring.append((-y,x,z) if along_y else (x,y,z))
        rings.append(ring)
    return _loft(rings,closed)

def _base_courses():
    parts=[]
    # 每面三分，交错竖缝。深灰芯材压在砖皮之后。
    for ix in range(9):
        low=54.685+ix*.116
        cuts=[-1,-.34,.34,1] if ix%2==0 else [-1,-.67,0,.67,1]
        for j,(u1,u2) in enumerate(zip(cuts,cuts[1:])):
            r1=.949*1.24; r2=.978*1.24+.004*sin(j*9+ix*25)
            vs=[]; fs=[]
            for z in (low,low+.110):
                for rr,u in ((r1,u1+.008),(r2,u1+.008),(r2,u2-.008),(r1,u2-.008)):
                    vs.append((rr,rr*u*sin(P)/cos(P),z))
            fs.extend(((3,2,1,0),(4,5,6,7)))
            for a in range(4):
                b=(a+1)%4
                fs.append((a,b,b+4,a+4))
            parts.append((vs,fs))
    return _join(parts)

def _chain(rout,ze,side):
    # 两端点不同高的悬链线，按弧长均布采样，末端落在垂脊顶。
    r0=.204; r1=rout/cos(P)
    z0=Z_TIE; z1=ze+.96
    D=r1-r0; a=12.55+.17*sin(side*2.31)
    b=D*.5-a*asinh((z1-z0)/(2*a*sinh(D/(2*a))))
    u0=sinh(-b/a); u1=sinh((D-b)/a)
    N=152; rings=[]
    for k in range(N+1):
        u=u0+(u1-u0)*k/N
        x=r0+b+a*asinh(u)
        z=z0+a*(sqrt(1+u*u)-sqrt(1+u0*u0))
        c=1/sqrt(1+u*u); s=c*u
        p,q=(.009,.015) if k%2 else (.015,.009)
        rings.append([(x-s*p*sin(j*pi/3), q*cos(j*pi/3), z+c*p*sin(j*pi/3))
                      for j in range(6)])
    return _loft(rings)

def geometry(rout=12.25,ze=47.205):
    """物件名、网格、材质键、连续平滑、方向、网格共享名。"""
    def add(name,mesh,mat='iron',smooth=True,angle=0,key=None):
        return name,mesh,mat,smooth,angle,key or name
    def ring(name,p,mat='iron',smooth=True,n=32):
        scale=1.24 if mat in ("ridge","tile","tile2") else 1.36 if "仰莲" in name else 1.
        return add(name,_lathe([(z,r*scale) for z,r in p],n,n==8),mat,smooth)
    yield ring('脊心 · 八角收头',[(53.00,1.06),(53.21,1.27),(53.32,1.29),
                                (53.40,1.21),(54.08,1.18),(54.13,1.22),
                                (54.22,1.22),(54.29,1.31),(Z_RIDGE,1.31)],'ridge',False,8)
    yield ring('刹座 · 下枋',[(Z_RIDGE,1.30),(54.45,1.30),(54.49,1.19),
                            (54.58,1.17),(54.61,1.04),(54.68,1.04)],'tile2',False,8)
    yield ring('刹座 · 砖芯',[(54.68,.952),(55.73,.952)],'tile',False,8)
    skin=_base_courses()
    for i in range(8):
        yield add('砖座 · 错缝砌体 %02d'%(i+1),skin,'ridge',False,2*P*i,'砖座单面')
    yield ring('刹座 · 叠涩',[(55.73,1.01),(55.82,1.01),(55.82,1.085),(55.91,1.085),
                                (55.91,1.17),(56.01,1.17),(56.04,1.24),(56.14,1.24),
                                (56.14,1.30),(56.22,1.30),(Z_BASE,1.26)],'tile2',False,8)
    yield ring('铁刹 · 仰莲托',[(Z_BASE,.80),(56.28,.87),(56.34,.87),(56.36,.77),
                           (56.50,.88),(56.63,.97),(56.78,1.02),(56.87,1.025)],'iron')
    l=_petal();l=([(x*1.32,y*1.30,z-.06) for x,y,z in l[0]],l[1])
    for i in range(16):
        yield add('仰莲 · 莲瓣 %02d'%(i+1),l,'iron',True,i*P,'仰莲瓣')
    # 2019 年侧面航拍中的铁刹轮廓，按上宽、覆钵、相轮、圆光分段拟合。
    body=[(56.83,1.08),(56.94,1.19),(57.26,1.24),(57.64,1.19),(57.98,1.08),
          (58.26,.91),(58.37,.81),(58.39,.91),(58.52,.91),(58.54,.74)]
    yield ring('铁刹 · 覆钵',body)
    yield ring('相轮 · 贯轴',[(58.49,.85),(58.64,.94),(59.94,.79),(60.07,.69),(60.16,.59)])
    for k in range(5):
        z=58.59+k*.366; r=1.08-.033*k
        yield ring('铁刹 · 相轮 %d'%(k+1),[(z+dz,r*f) for dz,f in
            [(-.105,.76),(-.068,.915),(-.065,.975),(-.045,1),(.052,1),(.060,.96),(.113,.855)]])
    # 小截面铸带穿过五重相轮，取航拍可见的竖向明暗节奏。
    def reed(points,wire,n=5):
        return _loft([[(r+wire*cos(j*2*pi/n),wire*sin(j*2*pi/n),z)
            for j in range(n)] for z,r in points])
    rib=reed(body,.024);line=reed([(58.49,1.065),(60.10,.945)],.022)
    for k in range(20):
        yield add('覆钵 · 瓣棱 %d'%k,rib,'iron',True,k*pi/10,'覆钵棱')
        if k%2==0:yield add('相轮 · 直棱 %d'%k,line,'iron',True,k*pi/10,'相轮棱')
    yield ring('铁刹 · 圆光下座',[(60.10,.91),(60.156,.87),(60.275,.54),(60.38,.25),(60.575,.142)])
    yield ring('刹顶 · 轴节',[(60.52,.112),(62.12,.132),(62.49,.088),(63.50,.064),(65.65,.031)],n=16)
    # 圆光的两圈交叉主肋及较细的辅肋。
    yield ring('刹顶 · 圆光心',[(60.59,.18),(60.99,.49),(61.35,.55),(61.65,.46),(62.01,.19)])
    for j in range(6):
        yield add('刹顶 · 圆光 %d'%(j+1),_arc(.706,61.313,.038 if j%3 else .052,0,2*pi,26,True),'iron',True,j*pi/6)
    for j in range(2):
        yield add('刹顶 · 仰月 %d'%(j+1),_arc(.365,62.532,.058,-1.376,1.376,20,False,j))
    yield ring('刹顶 · 圆光上座',[(62.01,.20),(62.08,.424),(62.159,.458),(62.235,.30),(62.27,.18)])
    yield ring('刹顶 · 宝盖',[(62.25,.146),(62.36,.216),(62.455,.235),(62.57,.19),(62.71,.082)])
    for i,(z,r) in enumerate(((63.19,.173),(64.09,.129),(65.61,.115))):
        yield ring('刹顶 · 宝珠 %d'%i,[(z+u*r,r*size) for u,size in
                  [(-1.23,.40),(-.72,.67),(-.32,.96),(.04,1),(.52,.91),(1.06,.42),(1.28,.26)]],n=12)
    yield ring('刹顶 · 收分',[(65.6,.067),(Z_TOP,.013)],n=12)
    for k in range(8):
        yaw=(2*k+1)*P
        yield add('仰月下 · 垂链 %02d'%(k+1),_chain(rout,ze,k),'iron',True,yaw)
        ear=_arc(.097,0,.031,0,2*pi,12,True)
        yield add('垂脊 · 锚耳 %02d'%(k+1),
                  ([(x+rout/cos(P),y,z+ze+1.0) for x,y,z in ear[0]],ear[1]),
                  'iron',True,yaw,'链耳')

def _iron(mats):
    """刹以铁材为主，避免套用铜铃材质。"""
    import bpy
    if 'iron' in mats: return mats['iron']
    m=bpy.data.materials.new('铁刹 · 风化暗铁')
    m.diffuse_color=(.083,.075,.066,1)
    m.use_nodes=True
    n=m.node_tree.nodes; link=m.node_tree.links.new
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value=.53
    p.inputs['Roughness'].default_value=.64
    nc=n.new('ShaderNodeTexNoise'); nc.location=(-640,200)
    nc.inputs['Scale'].default_value=4.4; nc.inputs['Detail'].default_value=3.
    ramp=n.new('ShaderNodeValToRGB'); ramp.location=(-350,200)
    lo,hi=ramp.color_ramp.elements
    lo.position=.27; lo.color=(.033,.036,.039,1.)
    hi.position=.76; hi.color=(.134,.097,.074,1.)
    link(nc.outputs['Fac'],ramp.inputs['Fac'])
    link(ramp.outputs['Color'],p.inputs['Base Color'])
    return m

def build(parent,collection,mats,rout=12.25,ze=47.205):
    """直接传入 roofs.build 中顶檐的 rout 与 ze，保证垂链锚点同步。"""
    import bpy
    materials=dict(mats,iron=_iron(mats))
    made=[]; data={}
    for name,(verts,faces),material,smooth,yaw,key in geometry(rout,ze):
        if key not in data:
            mesh=bpy.data.meshes.new('塔刹｜'+key)
            z0=min(p[2] for p in verts)
            mesh.from_pydata([(x,y,z-z0) for x,y,z in verts],[],faces)
            mesh.materials.append(materials[material])
            if smooth:
                for face in mesh.polygons: face.use_smooth=len(face.vertices)==4
            mesh.update()
            data[key]=(mesh,z0)
        mesh,z0=data[key]
        ob=bpy.data.objects.new('刹｜'+name,mesh)
        collection.objects.link(ob); ob.parent=parent
        ob.location.z=z0; ob.rotation_euler.z=yaw
        made.append(ob)
    return made

if __name__=='__main__':
    from collections import Counter
    parts=list(geometry()); total=0
    for name,(v,f),*_ in parts:
        edges=Counter((i,j) for q in f for i,j in zip(q,q[1:]+q[:1]))
        assert all(k==1 and edges[j,i]==1 for (i,j),k in edges.items()),name
        vol=0.
        for q in f:
            x,y,z=v[q[0]]
            for j in range(1,len(q)-1):
                a,b,c=v[q[j]]; d,e,h=v[q[j+1]]
                vol+=x*(b*h-c*e)+y*(c*d-a*h)+z*(a*e-b*d)
        assert vol>0,(name,vol)
        total+=sum(len(q)-2 for q in f)
    assert max(z for _,(v,f),*_ in parts for x,y,z in v)==Z_TOP
    assert total<40000
    print(len(parts),'objects,',total,'triangles, top Z',Z_TOP)
