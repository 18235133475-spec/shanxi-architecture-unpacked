"""第四版近景用的檐口、风铎、木作。建塔后调用 apply(scene)，长度为米。
劈裂、磨损、铸口均为示意。保留原锯面 UV、盲孔、销位、拆装路径。
"""
from math import sin,cos,pi
from random import Random


def view(t):
    """24 mm 横向画幅，9:16。目标压在铎肩稍前，先见风叶再见翼角。"""
    t=min(1.,max(0.,t))
    s=.63*t+.37*t*t*(3-2*t)
    # 角梁端面在铎心前 122 mm，檐兽高至 z=10.33，风叶最低在 8.323。
    az=(53.-10.1*s)*pi/180
    r=3.85-.205*s
    aim=(7.539-.054*s,-18.286-.012*s,9.068+.216*s)
    return ((aim[0]+sin(az)*r,aim[1]-cos(az)*r,8.015+.472*s),aim,57.+1.75*s)


class Surface:
    """沿用原有照片、AO 和外层雾。只在材质输入端叠加局部细节。"""
    def __init__(self,mat):
        from finish import tree
        self.mat=mat
        tr=mat.node_tree
        self.N,self.L=tree(tr)
        self.p=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        self.pos=next(n for n in tr.nodes if n.type=='TEX_COORD').outputs['Object']
        self.base=self.p.inputs['Base Color']
        self.original=self.base.links[0].from_socket
        self.normal=self.p.inputs['Normal']
        self.x=-1950
        self.y=-1550

    def node(self,name,**kw):
        n=self.N(name,self.x,self.y,**kw)
        self.x+=235
        if self.x>1550:
            self.x=-1950
            self.y-=660
        return n

    def put(self,inp,val):
        if hasattr(val,'node'):self.L(val,inp)
        else:inp.default_value=val

    def map(self,arg,a,b,c,d):
        n=self.node('MapRange')
        self.L(arg,n.inputs[0])
        for i,v in enumerate((a,b,c,d),1):n.inputs[i].default_value=v
        return n.outputs[0]

    def mix(self,f,a,b,op='MIX'):
        n=self.node('MixRGB');n.blend_type=op
        for i,v in enumerate((f,a,b)):self.put(n.inputs[i],v)
        return n.outputs[0]

    def math(self,op,a,b=0):
        n=self.node('Math');n.operation=op
        self.put(n.inputs[0],a);self.put(n.inputs[1],b)
        return n.outputs[0]

    def noise(self,pos,f,d):
        n=self.node('TexNoise',Scale=f,Detail=d,Roughness=.644)
        self.L(pos,n.inputs[0])
        return n.outputs[0]

    def bump(self,height,depth,amount,inv=False):
        n=self.node('Bump',Distance=depth,Strength=amount);n.invert=inv
        self.L(height,n.inputs['Height'])
        if self.normal.is_linked:self.L(self.normal.links[0].from_socket,n.inputs['Normal'])
        self.L(n.outputs[0],self.normal)

    def aged_tip(self,is_end=False):
        # 副阶南面专用。晾晒后的灰褐木端保留深浅脉络，端面水迹与顺纹板面分开。
        film=self.noise(self.pos,10.35,5.)
        pore=self.noise(self.pos,107.,3.)
        streak=self.math('ADD',film,self.map(pore,.26,.73,-.12,.13))
        tone=(.39,.56,.765,1.) if is_end else (.64,.80,.96,1.)
        brown=self.mix(1.,self.original,tone,'MULTIPLY')
        stain=self.map(streak,.23,.76,.49,1.42)
        wood=self.mix(1.,brown,stain,'MULTIPLY')
        if is_end:
            grain=self.node('Attribute');grain.attribute_name='横断面'
            edge=self.math('MULTIPLY',grain.outputs['Fac'],self.map(streak,.48,.72,0.,.36))
            wood=self.mix(edge,wood,(.127,.114,.102,1.))
            # 横断面上从下棱向髓心延伸的干裂。按角梁轴向投影，不使用屏幕坐标。
            plane=self.node('VectorMath');plane.operation='DOT_PRODUCT';self.L(self.pos,plane.inputs[0])
            plane.inputs[1].default_value=(-sin(pi/8),cos(pi/8),.40)
            height=self.node('SeparateXYZ');self.L(self.pos,height.inputs[0])
            side=self.math('SUBTRACT',plane.outputs[1],3.776)
            line=self.math('ABSOLUTE',self.math('ADD',side,self.map(pore,.28,.7,-.0033,.003)))
            width=self.map(height.outputs[2],9.398,9.536,.0056,-.001)
            distance=self.math('SUBTRACT',line,width)
            path=self.math('MULTIPLY',grain.outputs['Fac'],self.map(distance,-.0012,.0013,.90,0.))
            wood=self.mix(path,wood,(.006,.004,.003,1.))
            self.bump(path,.004,.48,True)
        self.L(wood,self.base)
        self.bump(pore,.0026,.38)

    def ceramic(self,key):
        # 一部分陶灰被水带走，露出旧胎。只在特写面的脊兽和瓦当上计算。
        amp=self.noise(self.pos,12.84,5.4)
        grit=self.noise(self.pos,97.,3.3)
        cloud=self.math('ADD',amp,self.map(grit,.33,.67,-.084,.084))
        patch=self.map(cloud,.27,.69,.40 if key=='tile' else .59,1.26)
        color=self.mix(1.,self.original,patch,'MULTIPLY')
        efflorescence=self.map(cloud,.65,.808,0.,.22)
        self.L(self.mix(efflorescence,color,(.32,.298,.26,1.)),self.base)
        self.bump(grit,.0031,.34)

    def copper(self):
        # 失光的铜绿呈断续斑块，常被擦拭的包浆露铜，粗糙度与颜色共用掩模。
        scale=self.node('VectorMath');scale.operation='MULTIPLY'
        self.L(self.pos,scale.inputs[0]);scale.inputs[1].default_value=(1.,1.,.68)
        film=self.noise(scale.outputs[0],15.4,5.2)
        grit=self.noise(self.pos,192.,2.5)
        patina=self.math('ADD',film,self.map(grit,.3,.7,-.061,.062))
        oxide=self.map(patina,.555,.697,.0,.82)
        polish=self.map(patina,.28,.445,.40,0.)
        coat=self.mix(polish,self.original,(.39,.217,.081,1.))
        self.L(self.mix(oxide,coat,(.041,.118,.099,1.)),self.base)
        self.L(self.map(patina,.345,.682,.31,.79),self.p.inputs['Roughness'])
        self.L(self.map(patina,.446,.68,.83,.18),self.p.inputs['Metallic'])
        self.bump(grit,.00105,.29)

    def timber(self):
        a=self.node('Attribute');a.attribute_name='木作刀痕'
        sep=self.node('SeparateXYZ');self.L(a.outputs['Vector'],sep.inputs[0])
        # 横向距裂心，以开口半宽为单位。随纤维方向收尖，伴随细小偏折。
        val=self.noise(self.pos,47.,3.3)
        shift=self.map(val,.29,.68,-1.32,1.32)
        d=self.math('ABSOLUTE',self.math('ADD',sep.outputs[0],shift))
        mask=self.math('ADD',d,sep.outputs[1])
        cut=self.map(mask,.12,1.13,.85,0.)
        rim=self.map(mask,1.07,2.24,.12,0.)
        polished=self.mix(rim,self.original,(.29,.188,.121,1.))
        tint=self.map(sep.outputs[2],-.4,.3,.6,1.3)
        wood=self.mix(1.,polished,tint,'MULTIPLY')
        # 沿栽销卯口收刀。以真实孔边为零点，2~5 mm 范围内零星露出浅木色。
        ch=self.node('Attribute');ch.attribute_name='卯口收刀'
        dist=self.node('VectorMath');dist.operation='ABSOLUTE';self.L(ch.outputs['Vector'],dist.inputs[0])
        axis=self.node('SeparateXYZ');self.L(dist.outputs[0],axis.inputs[0])
        nx=self.math('SUBTRACT',axis.outputs[0],.04575)
        ny=self.math('SUBTRACT',axis.outputs[1],.03375)
        edge=self.math('MAXIMUM',self.math('MAXIMUM',nx,ny),axis.outputs[2])
        cutback=self.math('MULTIPLY',self.map(edge,.0004,.0051,1.,0.),self.map(val,.406,.622,0.,.39))
        wood=self.mix(cutback,wood,(.48,.315,.175,1.))
        self.L(self.mix(cut,wood,(.018,.009,.004,1.)),self.base)
        self.bump(cut,.0023,.66,True)


def marks(ob,index,hip=False):
    """给原网格面角分配局部坐标，不切入栽销孔。第三通道为榫接面色差。"""
    me=ob.data
    rnd=Random(3586+index)
    dowel=ob.get('部类')=='销'
    if hip:
        # 角梁网格事先按局部木材长轴旋转了 90 度。
        c=cos(pi/8);s=sin(pi/8)
        def frame(vec):
            x,y,z=vec
            return c*x+s*y,-s*x+c*y,z
    else:
        def frame(vec):return tuple(vec)
    pts=[frame(v.co) for v in me.vertices]
    mins=[min(col) for col in zip(*pts)]
    maxs=[max(col) for col in zip(*pts)]
    scale=.38 if dowel else 1.
    data=[0.]*(len(me.loops)*3)
    # 各面使用一组参数以免木纹在原有网格分段处跳变。
    rules={}
    for f in me.polygons:
        norm=frame(f.normal)
        axis=max(range(3),key=lambda a:abs(norm[a]))
        sign=1 if norm[axis]>0 else -1
        face=frame(f.center)
        if hip:
            # 上下两根角梁都只有前端与下方侧面进入特写。
            upper=me.loops[f.loop_start].vertex_index>=len(pts)-108
            side=(axis,sign,upper)
        else:
            side=(axis,sign)
        if side not in rules:
            longitudinal=axis!=0
            size=maxs[0]-mins[0]
            at=mins[0] if hip or index%2==1 else maxs[0]
            toward=1 if at==mins[0] else -1
            width=rnd.uniform(.00098,.00230)*scale
            amount=min(size*.71,rnd.uniform(.19,.54))*scale
            slope=rnd.uniform(-.016,.019)
            enabled=(rnd.random()<(.42 if not dowel else .24))
            if hip or (index in (0,3,6) and axis==1):enabled=True
            if hip:
                width=.0046 if axis==0 else .0033
                at=-(18.+(.376 if upper else .22))/cos(pi/8)
                center=(9.488 if upper else 9.273) if axis==1 else (.034 if upper else -.062)
            else:
                k=2 if axis==1 else 1
                center=rnd.uniform(.32,.74)*(maxs[k]-mins[k])+mins[k]
            if not longitudinal:
                # 径向劈裂从端木外缘起，偏离年轮中心。
                at=9.61 if hip and upper else 9.158 if hip else maxs[2]
                toward=1 if hip and not upper else -1
                amount=(.15 if hip else .65*(maxs[2]-mins[2]))
                slope=rnd.uniform(-.35,.33)
            rules[side]=(width,amount,slope,at,toward,center,enabled)
        width,amount,slope,at,toward,center,enabled=rules[side]
        patina=0.
        if not hip and not dowel:
            # 刀口与盲孔底的木色，区别于露在外面的木面。
            outer=maxs[axis] if sign>0 else mins[axis]
            inner=abs(face[axis]-outer)>.009 and abs(norm[axis])>.993
            patina=(-.164 if axis!=2 else -.063) if inner else .015
        if hip and axis==0:patina=-.085
        for idx in f.loop_indices:
            x,y,z=pts[me.loops[idx].vertex_index]
            u=toward*((z if axis==0 else x)-at)
            v=(z if axis==1 else y)-center-slope*u
            data[3*idx:3*idx+3]=[v/width,max(0.,u)/max(.009,amount) if enabled else 8.,patina]
    a=me.attributes.new('木作刀痕','FLOAT_VECTOR','CORNER')
    a.data.foreach_set('vector',data)
    if index in (3,6,9,10) and not hip:
        at=.307 if index in (3,9) else .304
        h=maxs[2] if index in (3,6) else mins[2]
        pts=[(abs(x)-at,y,z-h) for x,y,z in pts]
        edge=[a for lp in me.loops for a in pts[lp.vertex_index]]
    else:
        # 相同材质下没有这类卯口的构件不参与收刀遮罩。
        edge=[1.,1.,1.]*len(me.loops)
    me.attributes.new('卯口收刀','FLOAT_VECTOR','CORNER').data.foreach_set('vector',edge)
    me.update()


def apply(sc):
    import common as c
    if sc.get('翼角磨耗_v4'):return
    for key in ('close_dark','close_wood','close_light'):
        Surface(c.mats[key]).timber()
    for idx,(part,_) in enumerate(c.hero_parts):
        marks(part,idx)
        if part.get('部类')!='销':
            for mod in part.modifiers:
                # 不叠加细分。只让外露构件现有的微倒棱稍有宽窄差。
                if mod.type=='BEVEL':mod.width*=1.14+(idx*13%7)*.041
    R=[o for o in c.cols['R0'].objects if o.type=='MESH' and o.name.startswith('檐0.南｜')]
    for obj in R:
        if '角梁与子角梁' in obj.name:
            obj.data=obj.data.copy()
            for j,m in enumerate(obj.data.materials):
                aged=c.mats['close_dark' if m==c.mats['dark'] else 'close_wood'].copy()
                aged.name='翼角特写 · 灰褐旧木'+str(j)
                Surface(aged).aged_tip(True)
                obj.data.materials[j]=aged
            obj['共享网格']='翼角特写单独网格'
            marks(obj,33,True)
            for mod in obj.modifiers:
                if mod.type=='BEVEL':mod.width=.0045
        elif any(k in obj.name for k in ('脊端轮廓','勾头与滴水','瓦口板与大小连檐','方头飞椽')):
            # 材质链接留在物体上，其他方位与楼层不变。
            for slot in obj.material_slots:
                m=slot.material
                key=next((k for k in ('tile','tile2','ridge','wood','dark','red') if c.mats[k]==m),None)
                if not key:continue
                aged=m.copy();aged.name='翼角特写 · '+m.name
                local=Surface(aged)
                if key in ('tile','tile2','ridge'):local.ceramic(key)
                else:local.aged_tip()
                slot.link='OBJECT';slot.material=aged
        elif '风铎' in obj.name:
            # 风叶顶点顺序和形态键不变，铜面、铸口内侧适当润饰。
            m=c.mats['bronze'].copy()
            m.name='翼角特写 · 失光铜与铜绿'
            for j,slot in enumerate(obj.data.materials):
                if slot==c.mats['bronze']:obj.data.materials[j]=m
            Surface(m).copper()
    sc['翼角磨耗_v4']=1
