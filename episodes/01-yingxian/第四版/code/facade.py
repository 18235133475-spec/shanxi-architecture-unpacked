"""应县佛宫寺释迦塔立面。米制，南向 -Y。对照说明见建筑外观/立面与木色.md。"""
from math import pi, tan, sin, cos
from common import Batch,levels,mats
K=tan(pi/8)

def outline(b,r,z0,z1,depth,mat,opening=0):
    """墙体前后斜接八角，门道按净宽留空。"""
    out=r+depth/2; inner=r-depth/2
    for xlo,xhi in ([(-1,-opening*.5),(opening*.5,1)] if opening else [(-1,1)]):
        def x(u,rad): return u*rad*K if u in (-1,1) else u
        v=[(x(u,d),-d,z) for z in (z0,z1) for u,d in ((xlo,out),(xhi,out),(xhi,inner),(xlo,inner))]
        f=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)]
        b.mesh(v,f,mat)
def rotate(b,az):
    ca,sa=cos(az),sin(az)
    b.v[:]=[(ca*x-sa*y,sa*x+ca*y,z) for x,y,z in b.v]
    b.finish()
def wall_skin():
    """一层墙面用连续抹灰纹理。红墙与白灰交界依物体高度轻微起伏，不叠放薄片。"""
    from finish import tree,rgb,ramp
    mat=mats['plaster'].copy()
    mat.name='外槽厚墙 · 朱土与灰面'
    mat.diffuse_color=rgb('834633')
    mats['earthen_wall']=mat
    t=mat.node_tree
    t.nodes.clear()
    N,L=tree(t)
    src=N('TexCoord',-1410,30).outputs['Object']
    def noise(y,scale,detail,dist):
        n=N('TexNoise',-1140,y,Scale=scale,Detail=detail,Roughness=.61,Distortion=dist)
        L(src,n.inputs[0])
        return n.outputs['Fac']
    def op(x,y,kind,v,w):
        n=N('Math',x,y);n.operation=kind
        for socket,arg in zip(n.inputs,(v,w)):
            if isinstance(arg,(float,int)):socket.default_value=arg
            else:L(arg,socket)
        return n.outputs[0]
    def mix(x,y,fac,lo,hi,method='MIX'):
        m=N('MixRGB',x,y);m.blend_type=method
        L(fac,m.inputs[0]);L(lo,m.inputs[1]);L(hi,m.inputs[2])
        return m.outputs[0]
    cloud=noise(40,.75,4.,.19)
    # 吸湿痕以重力方向为长轴，墙脚、原有涂层薄处优先露底。
    direction=N('VectorMath',-1210,760)
    direction.operation='MULTIPLY';direction.inputs[1].default_value=(7.,7.,.86)
    L(src,direction.inputs[0])
    tracks=N('TexNoise',-935,765,Scale=1.32,Detail=5.1,Roughness=.68,Distortion=.16)
    L(direction.outputs[0],tracks.inputs[0])
    fleck=noise(-290,3.8,4.,.35)
    grit=noise(-575,82.,3.3,.16)
    height=N('SeparateXYZ',-1140,320)
    L(src,height.inputs[0])
    # 斑块局部轻微失色，不勾画裂隙、门钉图案或假想的文物损坏。
    tone=op(-670,10,'ADD',op(-920,10,'MULTIPLY',cloud,.61),
                          op(-920,-175,'MULTIPLY',fleck,.39))
    def color(y,pairs):
        n=ramp(N('ValToRGB',-412,y),pairs)
        L(tone,n.inputs[0])
        return n.outputs[0]
    red=color(0,[(.26,'673D30'),(.48,'804535'),(.62,'90503C'),(.668,'98624B'),(.75,'A37B5A')])
    white=color(-255,[(.29,'9F9485'),(.50,'C4BAAB'),(.70,'CFC7BB')])
    # 抹灰线名义高度保持原值，扰动保持在厘米量级。下部微暗，表示墙脚积尘和潮色。
    jitter=op(-432,262,'MULTIPLY',op(-656,262,'SUBTRACT',tone,.5),.21)
    z=op(-117,345,'ADD',height.outputs[2],jitter)
    split=levels[1]['z0']+3.65
    mask=N('MapRange',94,329)
    L(z,mask.inputs[0]);mask.inputs[1].default_value=split-.007;mask.inputs[2].default_value=split+.007
    surface=mix(315,152,mask.outputs[0],red,white)
    weather=op(-669,725,'ADD',op(-786,1016,'MULTIPLY',tracks.outputs[0],.54),
                           op(-753,874,'MULTIPLY',tone,.46))
    noise_wear=op(-411,725,'ADD',op(-636,1149,'MULTIPLY',weather,.65),
                           op(-490,907,'MULTIPLY',grit,.35))
    # 斑驳局部细小，避免整墙出现同一种大朵云纹。
    oldwash=ramp(N('ValToRGB',-171,762),[(.33,'474037'),(.455,'BEB3A5'),(.58,'F6F0E7'),
                   (.627,'FBF7F1'),(.654,'DAC3AC'),(.704,'8C7969')])
    L(noise_wear,oldwash.inputs[0])
    washed=N('MixRGB',337,619);washed.blend_type='MULTIPLY';washed.inputs[0].default_value=.47
    import photo
    cov=N('VectorMath',-100,1782);cov.operation='MULTIPLY';cov.inputs[1].default_value=(.29,.29,.25)
    L(src,cov.inputs[0]);im=N('TexImage',212,1750);im.image=photo.image('red_plaster_weathered_diff_2k.jpg');im.projection='BOX';im.projection_blend=.025
    L(cov.outputs[0],im.inputs[0]);m=N('MixRGB',505,1762);m.blend_type='MULTIPLY';m.inputs[0].default_value=.29
    L(im.outputs[0],m.inputs[2]);L(surface,m.inputs[1]);L(m.outputs[0],washed.inputs[1]);L(oldwash.outputs[0],washed.inputs[2])
    # 破损以零碎浅色片状过渡，只用明暗不作病害定位。
    wear=N('MapRange',80,1010)
    L(noise_wear,wear.inputs[0]);wear.inputs[1].default_value=.642;wear.inputs[2].default_value=.694
    wear.inputs[3].default_value=.0;wear.inputs[4].default_value=.44
    plaster=N('MixRGB',569,525)
    L(wear.outputs[0],plaster.inputs[0]);L(washed.outputs[0],plaster.inputs[1])
    plaster.inputs[2].default_value=rgb('BBAD96')
    foot=N('MapRange',84,-118);L(z,foot.inputs[0])
    foot.inputs[1].default_value=levels[1]['z0']+.42
    foot.inputs[2].default_value=levels[1]['z0']+1.23
    foot.inputs[3].default_value=.41;foot.inputs[4].default_value=0.
    stain=N('MixRGB',551,122);stain.blend_type='MULTIPLY'
    L(foot.outputs[0],stain.inputs[0]);L(plaster.outputs[0],stain.inputs[1])
    stain.inputs[2].default_value=rgb('8D7A67')
    tooth=N('Bump',-320,-555,Strength=.39,Distance=.0023);L(noise_wear,tooth.inputs['Height'])
    irregular=N('Bump',0,-481,Strength=.26,Distance=.008)
    L(fleck,irregular.inputs['Height']);L(tooth.outputs[0],irregular.inputs['Normal'])
    sc=N('BsdfPrincipled',803,83,Roughness=.89)
    sc.inputs['Specular IOR Level'].default_value=.19
    L(irregular.outputs[0],sc.inputs['Normal']);L(stain.outputs[0],sc.inputs['Base Color'])
    L(sc.outputs[0],N('OutputMaterial',1092,85).inputs[0])

def mould(b,x,y,z,w,h,depth,lip,mat):
    """整块木板前脸四边斜削。y 是板背坐标，面朝 -Y。"""
    v=[(x+u*(w*.5-d),y-p,z+t*(h*.5-d)) for p,d in ((0,0),(depth-lip,0),(depth,lip))
       for u,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f=[(3,2,1,0),(8,9,10,11)]
    f.extend((j+k,j+(k+1)%4,j+(k+1)%4+4,j+k+4) for j in (0,4) for k in range(4))
    b.mesh(v,f,mat)

def ground():
    wall_skin()
    q=levels[1]
    lo=q['z0']; top=q['z1']-.162
    b=Batch('首层檐后障板与压缝木','F1')
    outline(b,10.92,top-.29,13.9,.104,'dark')
    outline(b,11.925,11.673,12.073,.076,'wood')
    outline(b,11.955,12.053,12.144,.143,'dark')
    b.finish(repeat=8)
    # 回廊深处的暗色内槽。避免穿过两道门的视线直接落在受光白墙。
    shade=mats['plaster'].copy()
    shade.name='内槽 · 退色粉底'
    shade.diffuse_color=(.121,.097,.082,1.)
    mats['inner_coat']=shade
    mm=shade.node_tree
    mm.nodes.clear()
    bs=mm.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value=(.129,.089,.069,1.)
    bs.inputs['Roughness'].default_value=.92
    bs.inputs['Specular IOR Level'].default_value=.19
    mm.links.new(bs.outputs[0],mm.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    ceiling=Batch('底层内槽 · 门内仰尘与铺地','F1')
    outline(ceiling,q['inner']+1.046,lo+4.177,lo+4.25,1.439,'dark')
    outline(ceiling,q['inner']+2.081,lo,lo+.013,3.14,'stone2')
    outline(ceiling,q['inner']+.464,lo+.445,lo+.497,.128,'dark')
    outline(ceiling,q['inner']+.464,lo+3.95,lo+4.053,.113,'dark')
    ceiling.finish(repeat=8)
    for face in range(8):
        b=Batch('底层双槽厚墙 · '+str(face+1),'F1')
        for j,(r,dp,span) in enumerate(((q['r']-.20,1.14,3.02),(q['inner'],.84,2.80))):
            front=r+dp/2
            cut=span if face in (0,4) else 0
            for a,d,t,m in [(0,.34,.07,'stone2'),(.34,.45,.11,'stone'),(.45,3.65,0,'earthen_wall' if not j else 'inner_coat'),
                            (3.65,4.09,0,'earthen_wall' if not j else 'inner_coat'),(4.09,7.64,0,'earthen_wall' if not j else 'inner_coat'),
                            (7.64,top-lo,0,'earthen_wall' if not j else 'inner_coat')]:
                outline(b,r,lo+a,lo+d,dp+t,m,cut if a<3.65 else 0)
            if cut:
                for sx in (-1,1):
                    # 两边门枕及立框。门扇沿墙折回，分板与背带保留通道净空。
                    xx=sx*(span/2-.077)
                    mould(b,xx,-front+.20,lo+1.86,.16,3.228,.307,.021,'dark')
                    mould(b,sx*(span/2-.143),-front-.091,lo+1.86,.055,3.228,.052,.011,'wood')
                    mould(b,xx,-front+.266,lo+.120,.263,.240,.463,.031,'stone2')
                    mould(b,xx,-front+.237,lo+.265,.229,.050,.392,.013,'stone')
                    for fidx in range(5):
                        b.box((sx*(span/2-.232),-front+.282+fidx*.264,lo+1.765),
                              (.128,.258,3.318),'red' if (fidx+face)%4 else 'dark')
                    for dz in (.498,1.778,3.065):
                        b.box((sx*(span/2-.322),-front+.81,lo+dz),(.052,1.294,.128),'dark')
                        for t in (.28,.66,1.07,1.326):
                            x0=sx*(span/2-.347)
                            b.cyl((x0,-front+t,lo+dz),(x0-.015*sx,-front+t,lo+dz),.017,'bronze',10)
                    # 门内两重套框，内侧衬板、门枕、铜轴与门边挂件都在门洞进深内。
                    for d in (.353,1.73,3.214):
                        b.cyl((sx*(span/2-.181),-front+.148,lo+d-.074),
                              (sx*(span/2-.181),-front+.148,lo+d+.074),.062,'bronze',16)
                    for u in (-.017,.119):
                        mould(b,sx*(span/2+.062),-front+u+.09,lo+1.886,.114,3.08,.163,.010,'wood' if u>0 else 'dark')
                    mould(b,sx*(span/2+.070),-front-.011,lo+3.312,.265,.188,.196,.021,'dark')
                    for zpin in (lo+.686,lo+2.987):
                        b.cyl((xx,-front-.115,zpin),(xx,-front-.14,zpin),.033,'bronze',18)
                    if j:
                        # 内圈两侧深木框与连续护壁，压暗从门外看进第二重的亮面。
                        for k in range(5):
                            xx=sx*(span/2+.12+k*.232)
                            mould(b,xx,-front+.01,lo+1.981,.227,3.09,.086,.012,'dark' if k%2==0 else 'wood')
                        for ht in (.571,2.317,3.541):
                            mould(b,sx*(span/2+.592),-front-.045,lo+ht,1.196,.134,.119,.009,'dark')
                for k in range(3):
                    mould(b,0,-front+.186,lo+3.49+k*.142,span+.39-.15*k,.142,.369-.034*k,.014,
                          'dark' if k!=1 else 'wood')
                # 额边做一道压木，门框与抹灰分开收口。
                mould(b,0,-front+.056,lo+3.8725,span+.15,.055,.236,.012,'dark')
                mould(b,0,-front+.264,lo+.068,span-.266,.136,.418,.022,'dark')
                mould(b,0,-front-.013,lo+.129,span-.264,.036,.148,.009,'wood')
                for sx in (-1,1):
                    mould(b,sx*.528,-front-.120,lo+3.607,.203,.137,.101,.023,'wood')
                    b.cyl((sx*.528,-front-.185,lo+3.607),(sx*.528,-front-.233,lo+3.607),.037,'bronze',16)
        rotate(b,face*pi/4)

def screens(i):
    # 航拍时左侧两层和顶层各有数扇开敞。逐面分开，避免镜像复制。
    panes={(2,1):(2,3),(3,1):(2,),(4,3):(2,3),(5,1):(3,4),(5,2):(4,)}
    base=_screen(i,())
    for face in range(8):
        holes=panes.get((i,face))
        if holes:
            base[face].data=_screen(i,holes)
def _screen(i,holes):
    q=levels[i]; z=q['z0']+.34; top=q['z1']-.408
    y=-q['r']-.040; w=q['w']/2; c=q['m']/2
    b=Batch('格扇 · 上棂与下裙板','F%d'%i)
    # 铺作内侧的隔板只作收口，避免透出成排的天光。
    outline(b,q['r']-.40,top-.01,q['ze']-.04,.11,'wood')
    outline(b,q['r']-.022,top-.028,top+.119,.118,'red')
    for n,(left,right,nleaf) in enumerate(((-w,-c,3),(-c,c,6),(c,w,3))):
        l=left+.208; r=right-.208; h=top-z
        pitch=(r-l)/nleaf
        # 深窗套及背衬。门缝只露出内圈的木色，保留内外明暗过渡。
        for u in (l+.029,r-.029):
            mould(b,u,y+.158,(top+z)/2,.104,h,.255,.010,'dark')
        mould(b,(r+l)/2,y+.098,z+.158,r-l,.061,.248,.009,'dark')
        mould(b,(r+l)/2,y+.159,top-.166,r-l,.061,.246,.008,'dark')
        for dz,depth,th,mat in ((.070,.145,.140,'dark'),(h-.067,.16,.134,'wood'),(h-.184,.114,.088,'red')):
            b.box(((l+r)/2,y,z+dz),(r-l,depth,th),mat)
        for j in range(nleaf):
            x=l+(j+.5)*pitch
            mat='wood' if (17*j+11*n+i*i+3*j*j)%13 in (1,4,10) else 'red'
            a=z+.14; d=top-.229; mid=a+(d-a)*.40
            if n==1 and j in holes:
                b.box((x,y+.81,(a+d)/2),(pitch+.02,.062,d-a+.03),'black')
                b.box((x,y+.4,d-.062),(pitch,.86,.087),'dark')
                for sign in [-1,1]:
                    if j+sign not in holes:
                        b.box((x+sign*(pitch/2-.06),y+.34,(a+d)/2),(.099,.78,d-a),'dark')
                continue
            b.box((x,y+.052,(mid+a)/2),(pitch-.012,.055,mid-a),'dark')
            # 防止裙板和横档重面，内板略退，保留四周斜削的明暗线。
            mould(b,x,y+.0245,(mid+a)/2-.007,pitch-.134,mid-a-.207,.059,.022,mat)
            for s in (-1,1):
                b.box((x+s*(pitch/2-.061),y-.041,(mid+a)/2-.007),(.022,.045,mid-a-.207),'dark')
            for side in (-1,1):
                b.box((x+side*(pitch/2-.027),y-.035,(a+d)/2),(.050,.095,d-a),'wood')
            for t in (a+.048,mid-.066,mid+.028,d-.051):
                mould(b,x,y+.014,t,pitch-.105,.09,.084,.009,mat)
            lo=mid+.072; hi=d-.096
            bars=max(3,round((pitch-.10)/.083))
            for k in range(1,bars):
                xx=x+(pitch-.10)*(k/bars-.5)
                b.box((xx,y-.026,(lo+hi)/2),(.023,.033,hi-lo),'dark' if (k*5+j*7+n+i)%11==0 else 'wood')
            for t in (.19,.50,.81):
                b.box((x,y-.005,lo+(hi-lo)*t),(pitch-.10,.023,.021),'wood')
            if n==1 and j in (2,3):
                xpin=x+(.31 if j==2 else -.31)*pitch
                b.cyl((xpin,y-.070,mid-.064),(xpin,y-.084,mid-.064),.045,'dark',12)
                b.cyl((xpin,y-.084,mid-.064),(xpin,y-.128,mid-.064),.029,'bronze',12)
    # 内槽遮蔽中空透视。外侧格扇仍然透空，观察时可读出回廊深度。
    outline(b,q['inner']+.038,z+.014,top-.016,.082,'dark')
    return b.data() if holes else b.finish(repeat=8)
def rail(i):
    q=levels[i]; z=q['z0']+.34; r=q['r']+1.319
    b=Batch('平坐外缘 · 寻杖栏杆','F%d'%i)
    n=6; w=2*r*K
    for dz,dep,h,m in ((.043,.185,.086,'dark'),(.157,.108,.079,'red'),(.507,.079,.064,'red'),(.878,.132,.087,'red'),(.934,.118,.025,'wood')):
        outline(b,r,z+dz-h/2,z+dz+h/2,dep,m)
    outline(b,r+.049,z+.824,z+.846,.063,'wood')
    outline(b,r+.061,z+.426,z+.445,.032,'dark')
    for j in range(n):
        x=w*(j/n-.5)
        # 束腰、柱帽与寻杖接缝。望柱上方再收一折，长面接近檐板。
        for ht,width,th,ma in ((.115,.155,.048,'wood'),(.763,.141,.05,'dark'),(.952,.165,.035,'dark'),
                               (1.047,.123,.028,'wood'),(1.102,.046,.021,'wood')):
            b.box((x,-r,z+ht),(width,width,th),ma,-pi/8 if not j else 0)
        for a,d,t,m in ((.087,.874,.124,'red'),(.874,.984,.147,'wood'),(.984,1.058,.108,'red'),(1.058,1.092,.082,'wood')):
            b.box((x,-r,z+(a+d)/2),(t,t,d-a),m,-pi/8 if not j else 0)
        for k in range(1,4):
            u=x+w/n*k/4
            b.box((u,-r,z+.512),(.052,.06,.633),'wood' if (k+j*3+i)%7 in (1,4) else 'red')
            for dh in (.244,.781):
                b.box((u,-r,z+dh),(.082,.075,.021),'dark' if dh<.5 else 'wood')
        for sx in (-1,1):
            end=w/2 if j==0 and sx==-1 else x
            b.beam((end+.037*sx,-r,z+.666),(end+sx*.247,-r,z+.834),.042,.039,'dark')
    b.finish(repeat=8)

def boards(i):
    """仅示意现场旧匾的位置和边框，画面不填文字。"""
    q=levels[i]
    b=Batch('正面匾框 · 斜削木口','F%d'%i)
    y=-q['r']-.61
    w,h={0:(3.49,1.08),2:(2.76,.88),3:(3.61,1.27),4:(3.58,1.22),5:(3.40,1.21)}[i]
    z=q['z1']-h*.5-.036
    # 匾框以斜削木口、乌漆面和低亮铜线为主，依然完整留白。
    mould(b,0,y+.159,z,w,h,.135,.023,'dark')
    mould(b,0,y+.024,z,w-.077,h-.077,.068,.016,'red')
    mould(b,0,y-.044,z,w-.238,h-.238,.021,.010,'black')
    ww=w-.191;hh=h-.191; strip=.030 if i in (0,3) else .025
    for s in (-1,1):
        mould(b,0,y-.044,z+s*hh/2,ww+strip,strip,.043,.007,'bronze')
        mould(b,s*ww/2,y-.044,z,strip,hh-strip,.043,.007,'bronze')
        # 框后短木落到横枋。两端退台收边，减弱单层黑色矩形的剪影。
        b.box((s*w*.335,y+.357,z+h*.5-.177),(.095,.421,.107),'dark')
        for t in (-1,1):
            x0=s*(ww/2-.071)
            z0=z+t*(hh/2-.040)
            mould(b,x0,y-.065,z0,.105,.033,.026,.006,'dark')
            mould(b,s*(ww/2-.04),y-.065,z+t*(hh/2-.092),.032,.069,.026,.006,'dark')
    b.finish()
def build():
    ground()
    for i in range(2,6):
        screens(i); rail(i); boards(i)
    boards(0)
