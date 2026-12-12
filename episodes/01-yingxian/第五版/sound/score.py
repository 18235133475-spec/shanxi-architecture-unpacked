"""应县木塔 · 檐下，70 秒导演剪辑。
用 python3 score.py 合成 48 kHz / 24 bit 立体声。依赖 numpy、scipy、imageio_ffmpeg。
使用 --stems 同时导出音乐、环境、动作及空间四条同起点浮点分轨。
按 CUTS 数量传 --cuts ... 可重新对齐画面事件，各发音和空间混响保留自然衰减。
所有声部均由程序合成，不含外部音乐、录音或语音。
"""
from pathlib import Path
import argparse, os, subprocess, json, time
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent
FF=imageio_ffmpeg.get_ffmpeg_exe()
SR=48000
# 标称秒与剪辑目标秒。一律以镜头开始点为准。
CUES=[0,2.5,6,9.5,13,13.3,18.5,23,26.5,34.5,38,43,48.5,50.5,52.5,55.25,56.5,58.75,59.5,62,65.55,66.5,70]
CUTS=list(CUES)
if __name__=='__main__':
    options=argparse.ArgumentParser(description='应县木塔 · 檐下')
    options.add_argument('--cuts', type=float, nargs=len(CUES), default=CUTS, help='画面切点，秒')
    options.add_argument('--stems', action='store_true', help='同时保存四条分轨')
    args=options.parse_args()
    CUTS=args.cuts
    if CUTS[0]!=0 or np.any(np.diff(CUTS)<=0) or not np.isfinite(CUTS).all():
        options.error('剪辑点需从零开始，按时间递增。')
DUR=CUTS[-1]; N=round(SR*DUR)
rng=np.random.default_rng(10561212)
U=rng.uniform
TW=2*np.pi
def clock(t):
    if t<0:return t
    if t>CUES[-1]:return t-CUES[-1]+DUR
    return np.interp(t,CUES,CUTS)
def grid(sec):return np.arange(round(sec*SR))/SR
def note(mi):return 440*2**((mi-69)/12)
def filt(x,lo,hi,n=2):
    sos=signal.butter(n,[lo,hi],btype='bandpass',fs=SR,output='sos') if lo>0 else signal.butter(n,hi,fs=SR,output='sos')
    return signal.sosfilt(sos,x,axis=0)
def norm(x):
    return x/max(1e-8,np.max(np.abs(x)))
def rms(x):return np.sqrt((x*x).mean())
def noise(t,lo,hi,n=2):
    s=filt(rng.standard_normal(len(t)),lo,hi,n)
    return s/max(1e-10,rms(s))
def smooth(t,rate=3.5):
    m=max(3,int(rate*t[-1])+2)
    return np.interp(t,np.linspace(0,t[-1],m),rng.standard_normal(m))
def fade(w):
    return (1-np.cos(np.pi*np.clip(w,0,1)))*.5
def env(t,attack,tail):
    return fade(t/attack)*fade((t[-1]-t)/tail)
def mono(n):return np.zeros(n,np.float32)
def stereo():return np.zeros((N,2),np.float32)
music=stereo(); field=stereo(); fx=stereo()
near=mono(N);far=mono(N)
def place(buf,x,start):
    while len(x):
        k=start%N;l=min(N-k,len(x))
        buf[k:k+l]+=x[:l];x=x[l:];start+=l
def put(buf,t,x,amp,pan=0,send=(.07,.12)):
    x=(x*amp).astype('f')
    start=round(clock(t)*SR); p=np.pi*(1+pan)/4
    lag=round(.00046*pan*SR)
    place(buf[:,0],x*np.cos(p),start+max(0,lag))
    place(buf[:,1],x*np.sin(p),start+max(0,-lag))
    if send[0]:place(near,x*send[0],start)
    if send[1]:place(far,x*send[1],start)
def reson(x,hz,q):
    return signal.lfilter(*signal.iirpeak(hz,q,fs=SR),x)
def soundboard(x,scale=1.):
    y=.44*x
    for freq,q,a in [(135,6,.4),(220,7,.16),(302,6,.6),(414,7,.72),(554,8,.56),(785,8,.45),(1150,4,.18),(2088,4,.32),(2901,4,.18)]:
        y+=a*reson(x,freq*scale,q)
    return y

def pluck(pos,m,sec,a,pan=0,slide=0,delay=.39,bend=.31):
    f=note(m)
    t=grid(sec)
    # 弦的初始拉伸、手指小幅吟猱及按音产生的短滑音。
    gl=fade((t-delay)/bend)
    cent=7*np.exp(-t/.049)+6.8*fade((t-.21)/.34)*np.sin(2*np.pi*(U(4.2,5.1)*t+.025*smooth(t)))+1.6*smooth(t)
    phi=(TW/SR)*f*np.cumsum(2**((cent+100*slide*gl)/1200))
    s=0.;pick=U(.119,.225);stiff=U(.000049,.000106)
    for h in range(1,min(30,int(9200/f))+1):
        amp=np.sin(h*np.pi*pick)*h**(-1.06)/(1+(h*f/4700)**2)
        tm=U(.94,1.06)*1.28/(.61+.156*h+.002*h*h)
        rad=h*np.sqrt(1+stiff*h*h)
        s+=amp*np.sin(rad*phi+U(-.65,.65))*np.exp(-t/tm)
    touch=.115*noise(t,650,4200)*np.exp(-t/.012)+.18*np.sin(TW*(92*t+4*(1-np.exp(-86*t))))*np.exp(-t/.017)
    if slide:
        touch+=.019*noise(t,1250,4450)*np.exp(-((t-delay-bend*.4)/(bend*.33))**2)*np.exp(-delay/.65)
    s=soundboard((s*(1+.13*np.sin(TW*U(.68,1.1)*t))+touch)*env(t,.0016,min(.36,sec*.32)),U(.97,1.04))
    put(music,pos,norm(s),a,pan,(.09,.49))

def strings(pos,sec,notes,level,attack,decay):
    t=grid(clock(pos+sec)-clock(pos))
    for mi,weight,pan in notes:
        f=note(mi)
        for j in [-1,1]:
            # 琴弓与弦接触速度不均，泛音振幅缓慢起落。
            cents=j*U(1.,4.)+U(2.,8.)*smooth(t,1.7)+U(1.5,6.5)*np.sin(TW*(U(4.3,5.4)*t+U(0,1)+.065*smooth(t,2)))
            phi=TW/SR*f*np.cumsum(np.exp2(cents/1200))
            s=0.
            for h in range(1,12):
                mod=.79+.18*smooth(t,U(.9,2.4))
                s+=h**(-1.33)*np.sin(h*phi+U(0,TW))*mod/(1+(f*h/1930)**2)
            s+=(.025*noise(t,164,870)+.006*noise(t,1090,3280))*(.85+.31*smooth(t,4))
            s*=env(t,attack*U(.8,1.06),decay*U(.78,1.05))*(1+.115*smooth(t,1.6))
            put(music,pos,s,level*weight*.57,pan+j*.18,(.014,.37))

def bell(pos,base,level,pan,sec,big=False):
    t=grid(sec)
    # 多阶铜腔，近频分裂导致慢拍，铃口有一个短促击发音。
    modes=[(.497,.26,2.99),(1,.86,3.63),(1.494,.39,2.9),(1.997,.38,2.35),(2.31,.13,1.3),(2.976,.25,1.2),(3.984,.108,.85),(5.17,.116,.65),(6.33,.141,.46),(8.127,.062,.26),(10.303,.06,.21),(13.4,.063,.167),(18.67,.061,.112),(23.71,.04,.087)] if big else [(1,.57,1.19),(1.482,.76,.91),(2.037,.53,.56),(2.51,.18,.36),(3.156,.31,.4),(4.071,.18,.21),(4.85,.17,.15),(5.67,.2,.069),(7.82,.11,.045),(9.117,.088,.03)]
    s=0.
    for k,amp,decay in modes:
        f=base*k
        phase=U(0,TW)
        d=U(.48,1.31) if big else U(1.22,5.3)
        theta=TW*f*t + phase + .33*np.exp(-t/.019)
        s+=amp*(np.cos(theta)+U(.33,.76)*np.cos(theta+TW*d*t+U(-1,1)))*np.exp(-t/(decay*U(.94,1.09)))
    s+=.165*noise(t,800 if big else 1800,5360)*np.exp(-t/.012)+.72*np.sin(TW*(base*.73*t+3*(1-np.exp(-t/.004))))*np.exp(-t/.022)
    y=s*env(t,.0034 if big else .0014,.89 if big else .37)
    put(fx,pos,norm(y),level,pan,(.08,.49 if big else .66))

def drum(pos,m,lev,sec,pan=0,stick=.7):
    t=grid(sec);f=note(m)
    decay=sec/4.6; s=0
    # 松弛鼓皮的基频和非整数倍振型，击面短促，低频在尾部下沉。
    for k,vol,tn in [(1,1,1),(1.586,.39,.75),(2.138,.30,.55),(2.296,.2,.37),(2.655,.245,.35),(3.151,.21,.24),(4.264,.12,.18),(6.435,.1,.11)]:
        s+=vol*np.sin(TW*(k*f*(t+.013*(1-np.exp(-t/.031))+.010*(1-np.exp(-t/.2))))+U(-.3,.3))*np.exp(-t/(tn*decay))
    s+=stick*(.38*noise(t,135,725)*np.exp(-t/.025)+.13*noise(t,1050,3800)*np.exp(-t/.012))
    put(music,pos,norm(s*env(t,.0022,.19)),lev,pan,(.06,.32))
def wood(pos,f,vol,pan,kind=0):
    t=grid(.65)
    # 四组木料敲击模态。音头叠入另一条滞后振动，模拟木件吃力。
    y=0.
    for k,ww,tt in [(1.,1,.105),(1.465,.48,.072),(2.71,.61,.064),(4.32,.34,.027),(6.35,.3,.022),(8.06,.122,.011),(9.23,.08,.021)]:
        y+=np.sin(TW*k*f*U(.976,1.024)*t+U(-1.,1.))*ww*np.exp(-t/(tt*U(.74,1.19)))
    y+=.41*noise(t,215,1560)*np.exp(-t/.017)+.24*noise(t,650,4340)*np.exp(-t/.008)
    y+=.35*np.sin(TW*(.48*f*t+1.7*(1-np.exp(-t/.009))))*np.exp(-t/.057)
    if kind:
        y+=.33*np.interp(t-.019,t,y,left=0)
    put(fx,pos,norm(y*env(t,.00086,.09)),vol,pan,(.22,.29))
def slide_wood(pos,sec,f,vol,pan):
    t=grid(sec)
    rub=smooth(t,12)
    r=(.27+.67*fade((rub+1)/1.85))
    pitch=f*(1.04-.29*fade(t/sec)+.027*smooth(t,21)+.021*np.sin(TW*t*17))
    phi=np.cumsum(pitch)*(TW/SR)
    squeak=(np.sin(phi)+.42*np.sin(2.001*phi)+.19*np.sin(3.03*phi))
    scr=noise(t,249,1120)*.7+noise(t,1980,3200)*.13
    y=(squeak+scr)*r*(1+.32*smooth(t,63))*env(t,.14*sec,.28*sec)
    put(fx,pos,norm(y),vol,pan,(.18,.23))

def gust(pos,sec,vol,peak=.63,dark=0.,pan=0):
    t=grid(clock(pos+sec)-clock(pos));q=t/t[-1]
    for side in (-1,1):
        dyn=fade(q/peak)*fade((1-q)/(1-peak))
        x=(noise(t,44,115,3)*.64+noise(t,129,571,3)*.34+noise(t,432,1312)*(.08+.15*dyn)+noise(t,1705,5965)*(.03+.115*dyn))*(1+.085*smooth(t,8))
        x*=dyn**1.86
        if dark:x=filt(x,33,530)
        put(fx,pos,norm(x),vol,pan+side*.51,(.01,.25))
def outdoors():
    # 首尾共用一阵风。切入暗层时让檐口的风声变远，微距时将注意力交给木销。
    t=grid(DUR+1);p=grid(DUR)
    shade=1-.86*fade((p-clock(26.04))/.54)*fade((clock(34.75)-p)/.59)
    shade*=1-.61*fade((p-clock(49.85))/.96)*fade((clock(60.12)-p)/1.43)
    for side in [-1,1]:
        wnd=0.
        for lo,hi,g in [(42,190,.41),(161,600,.42),(654,1510,.18),(1950,5090,.104),(4370,9450,.051)]:
            wnd+=noise(t,lo,hi)*g*(.85+.25*smooth(t,.95)+.19*smooth(t,4))
        x=wnd*env(t,.18,.16)*(.79+.19*np.sin(TW*(.21*t+.3*side))+.12*smooth(t,1.1))
        x[:SR]=x[:SR]*np.sin(t[:SR]*np.pi/2)+x[N:]*np.cos(t[:SR]*np.pi/2)
        put(field,0,x[:N]*shade,.0117,side*.85,(0,0))
    del t,p,wnd,x,shade
    # 两侧远处飞鸟，只在外景中听见。
    for pos,dur,pitch,lev,pan in [
        (.88,.32,2360,.008,-.67),(1.34,.245,2540,.006,-.65),(3.12,.41,3100,.004,.47),
        (8.37,.38,2280,.006,.41),(8.82,.33,2490,.004,.45),
        (19.32,.32,2534,.005,.68),(19.86,.22,2960,.004,.66),
        (35.82,.39,2400,.005,-.42),(36.21,.245,2720,.005,-.27),
        (64.92,.45,2693,.007,-.42),(68.93,.31,2434,.005,.67)]:
        t=grid(dur)
        phase=np.cumsum((.91+.22*fade(2*t/dur)-.29*fade((t-.39*dur)/(.61*dur))+.012*np.sin(TW*58*t)+.009*smooth(t,82))*pitch)*TW/SR
        x=(np.sin(phase)+.071*np.sin(2*phase)+noise(t,1900,4300)*.055)*env(t,dur*.28,dur*.58)
        put(field,pos,x,lev,pan,(0,.32))

def small_room():
    # 暗层中风声收窄，加一层深处低频木腔。微距中使用更近的粗糙端面摩擦声。
    for side in [-1,1]:
        t=grid(clock(34.95)-clock(26.09))
        x=noise(t,66,183)*.57+noise(t,192,387)*.22+noise(t,413,656)*.08
        x*=env(t,.76,.83)*(.73+.16*smooth(t,1.7))
        put(field,26.09,x,.0095,side*.48,(.25,.045))
    for pos,sec,f,level,pan in [(54.67,.73,527,.05,-.08),(57.29,1.56,292,.054,.1),(58.47,.37,261,.074,-.08)]:
        t=grid(sec)
        s=noise(t,175,1320)*.86+noise(t,1720,6520)*.21
        s=(s*.38+reson(s,f,4)*.96+reson(s,f*2.31,6)*.58)
        s*=env(t,.41*sec,.12*sec)*(.56+.19*smooth(t,40)+.09*smooth(t,124))
        put(fx,pos,norm(s),level,pan,(.24,.046))

def write_score():
    outdoors()
    small_room()
    # 同一段旋律在开头向上发问，尾段落回主音，末尾让给近处的风铎。
    bell(.046,note(50)*.999,.476,-.08,8.67,True)
    D=[(38,.79,-.14),(45,.67,.16),(57,.39,.43),(62,.27,-.39)]
    Dm=[(38,.83,-.11),(45,.63,.19),(53,.43,-.37),(57,.49,.37),(62,.27,.51)]
    F=[(41,.84,-.14),(48,.74,.18),(57,.61,-.48),(65,.26,.44)]
    G=[(43,.81,-.09),(50,.64,.21),(57,.41,.51),(60,.28,-.4)]
    C=[(36,.89,-.19),(43,.71,.2),(50,.5,-.39),(55,.49,.4),(60,.32,.46)]
    for row in [
        (.18,6.73,D,.075,1.56,2.33),
        (4.94,5.69,G,.075,1.68,1.98),
        (8.67,5.19,C,.078,1.56,1.62),
        (12.15,7.63,Dm,.104,1.36,2.43),
        (17.47,6.31,F,.084,2.02,1.88),
        (22.06,5.17,G,.081,1.68,1.49),
        (25.77,6.19,[(38,.71,-.12),(45,.56,.21),(50,.36,.14)],.068,1.03,2.28),
        (29.83,5.78,[(41,.62,-.11),(48,.59,.17),(55,.29,.25)],.063,1.72,1.7),
        (33.62,5.81,G,.084,1.57,1.91),
        (37.16,7.24,C,.089,1.37,2.2),
        (42.26,6.95,Dm,.079,1.9,2.19),
        (47.17,5.81,G,.074,1.74,2.05),
        (51.25,5.73,[(38,.75,-.11),(45,.52,.2),(57,.38,.36)],.063,1.73,2.26),
        (55.72,4.58,[(43,.56,.04),(50,.54,.23),(60,.27,-.37)],.066,1.22,1.94),
        (58.94,4.32,C,.088,1.37,1.68),
        (61.34,6.76,Dm+[(69,.19,.61)],.103,1.51,2.64),
        (64.97,4.78,D,.061,1.65,2.47)
    ]:strings(*row)

    for row in [
        # 看檐与窗。首句留一个空拍，下一句向下回答。
        (1.136,50,3.25,.229,-.21),(1.982,57,2.91,.191,.15),(2.483,60,3.34,.263,.18,2,.22,.46),
        (4.132,65,2.18,.161,.14),(4.915,62,2.58,.188,-.01),
        (5.793,43,3.07,.153,-.29),(6.037,55,3.76,.231,-.15,2,.64,.45),
        (7.443,60,2.41,.196,.19),(8.251,57,2.42,.155,.21),
        (9.497,48,3.3,.226,-.23),(9.68,55,2.4,.173,.14),
        (10.542,60,2.47,.207,.22,2,.21,.55),(11.742,57,2.55,.173,.11),
        # 塔身分开，之后用四个音沿暗层上行。
        (12.941,45,2.87,.196,-.29),(13.201,50,3.63,.321,-.16),(13.333,65,3.68,.265,.21),
        (14.665,62,2.53,.219,.17),(15.436,60,1.76,.161,.15),(15.89,57,3.28,.251,.04,-2,.63,.39),
        (17.413,50,2.87,.198,-.19),
        (18.585,53,2.48,.19,-.16),(19.251,57,2.32,.161,-.06),
        (19.923,60,2.48,.192,.11),(20.604,65,3.4,.209,.25,-2,.59,.48),
        (22.314,60,2.23,.152,.15),(23.008,55,3.59,.234,-.17,2,.6,.41),
        (24.513,62,2.86,.181,.09),(25.226,60,2.12,.156,.12),
        # 暗层的三个低音隔开，让木头和空间成为前景。
        (26.566,38,4.26,.257,-.08),(27.891,50,3.47,.164,.14,2,.63,.63),
        (29.863,53,2.62,.147,-.07),(31.385,48,3.68,.219,-.12),
        (32.879,55,2.42,.16,.11,2,.31,.48),
        # 五层与斗拱。
        (34.547,43,3.31,.219,-.2),(34.852,62,3.07,.213,.22),
        (35.724,60,2.46,.174,-.04),(36.129,57,2.89,.184,-.16,-2,.25,.48),
        (37.742,48,2.56,.172,-.26),(37.905,55,2.86,.221,-.08),(38.011,62,3.43,.288,.14),
        (39.231,60,2.78,.195,.17),(39.821,55,2.62,.198,-.08),
        (40.74,57,2.67,.225,-.06,3,.46,.47),(42.109,62,2.78,.211,.17),
        (43.068,50,3.46,.238,-.21),(43.782,57,2.12,.14,-.04),
        (44.171,65,3.56,.212,.24,-3,.42,.59),
        (45.932,60,2.62,.183,.06),(46.809,57,2.96,.166,-.14),
        (48.517,55,3.47,.213,-.08),(49.146,62,2.12,.135,.13),
        # 上件合严前刻意留出空间，避免用音乐覆盖木销声。
        (50.532,60,3.92,.186,.16,-3,.76,.54),(52.619,50,3.25,.221,-.12),
        (53.816,57,2.24,.139,.04),(56.521,55,2.54,.166,.12),
        # 合塔，重奏开场主题。
        (59.547,48,3.24,.223,-.17),(60.181,55,2.21,.18,-.1),
        (60.795,60,2.67,.195,.17),(61.538,62,2.54,.196,.12),
        (61.891,65,2.81,.218,.19),(62.023,69,3.57,.276,.14),(62.089,50,3.93,.278,-.19),
        (63.475,65,2.41,.21,.11),(64.202,60,2.25,.137,-.04,2,.2,.4),
        (65.537,50,3.81,.237,-.18),(65.626,62,3.88,.21,.17)
    ]:pluck(*row)

    for row in [
        (.073,38,.423,2.9,-.04,.37),(2.514,45,.162,1.32,.11,.33),
        (6.029,43,.217,1.84,-.08,.28),(9.505,36,.238,2.05,-.03,.32),
        (12.663,45,.147,1.28,-.21,.46),(13.287,38,.543,3.35,.03,.53),
        (15.871,38,.224,2.21,-.05,.18),(18.501,41,.339,2.59,.04,.34),
        (23.025,43,.262,2.23,.06,.2),(26.493,38,.245,2.43,.01,.21),
        (34.517,43,.255,2.18,.02,.18),(37.655,43,.161,1.26,.14,.37),
        (38.03,36,.402,2.74,-.06,.59),(40.791,36,.235,1.76,-.15,.36),
        (43.061,38,.256,2.29,.02,.38),(48.512,43,.226,1.93,.05,.29),
        (50.544,43,.183,1.76,.08,.14),(52.621,38,.159,1.86,-.04,.11),
        (59.539,36,.227,2.26,.09,.29),(61.581,45,.19,1.02,-.19,.43),
        (62.031,38,.486,3.28,-.04,.58),(65.551,38,.369,2.93,.03,.22)
    ]:drum(*row)
    for row in [
        (1.68,1.46,.109,.55),(8.33,2.11,.079,.55),
        (12.189,1.911,.164,.57),(13.66,3.75,.085,.41,1,-.18),
        (17.32,2.05,.103,.56),(21.846,2.15,.117,.53),
        (25.57,1.76,.132,.52,1),(33.54,1.82,.134,.58),
        (36.9,1.93,.144,.55),(39.682,2.56,.105,.42,1,.21),
        (47.21,1.97,.081,.65,1),(49.69,1.34,.097,.61,1),
        (58.859,1.31,.081,.53),(60.867,2.14,.156,.53),
        (63.574,3.31,.146,.59),(68.08,2.53,.078,.63,1)
    ]:gust(*row)
    for row in [
        (13.321,153,.221,-.13,1),(13.545,267,.093,.29),
        (14.758,191,.103,-.29),(15.991,275,.081,.34),(17.244,209,.089,-.22),
        (18.517,155,.151,.09,1),(23.008,182,.103,-.28),
        (26.531,107,.181,-.16,1),(26.788,173,.075,.22),(29.357,139,.123,-.28,1),
        (31.277,221,.061,.33),(33.252,155,.077,.29),
        (38.038,172,.261,-.09,1),(38.321,286,.122,.44),(39.172,210,.152,-.31),
        (39.879,151,.18,.23,1),(40.651,223,.145,-.32),(41.491,189,.166,.26),
        (42.161,261,.09,-.16),(43.068,177,.155,-.09),(45.67,196,.109,.14),
        (48.491,217,.092,-.15),(50.536,257,.097,.07),
        (55.252,297,.219,-.06),(55.284,169,.098,.08),
        (58.751,135,.351,-.03,1),(58.818,249,.122,.1),
        (59.546,181,.137,-.09),(62.022,114,.265,-.08,1),
        (62.971,239,.109,.18),(63.629,191,.144,-.18),(64.31,164,.148,.1),
        (64.962,173,.121,-.14),(65.372,136,.251,-.055,1),(65.481,274,.098,.21)
    ]:wood(*row)
    for row in [
        (13.189,.71,225,.059,-.24),(14.219,.73,176,.061,.32),(15.51,.56,162,.049,-.18),
        (26.28,.66,144,.072,-.29),(28.804,.64,187,.047,-.24),(32.571,.73,163,.044,.26),
        (37.902,.79,196,.073,-.26),(39.43,.69,277,.067,.26),(40.87,.72,214,.067,-.24),
        (42.472,.73,153,.062,.29),(45.254,.51,216,.048,.15),
        (54.772,.526,281,.043,-.13),(57.67,1.083,146,.078,.09),
        (62.656,.72,192,.059,.22),(63.669,.59,207,.061,-.22),(64.622,.797,139,.075,-.16)
    ]:slide_wood(*row)
    for row in [
        (3.421,659,.037,-.58,2.13),(9.872,587,.046,.39,2.52),
        (18.761,526,.049,-.47,2.47),(35.067,593,.054,.36,2.77),
        (62.193,note(62),.158,.13,4.91,True),
        (66.698,586,.229,.21,3.71),(67.279,591,.106,.24,2.93),(67.963,881,.073,-.37,2.25),
        (68.696,582,.121,.18,3.07),(69.364,586,.056,.21,2.62)
    ]:bell(*row)

def echo():
    wet=stereo()
    for src,length,t60,pred,cut in [(near,1.41,.88,.012,5650),(far,4.79,3.21,.041,3780)]:
        t=grid(length)
        for k in range(2):
            tail=filt(rng.normal(size=len(t)),117,cut)
            tail+=(.54*filt(rng.normal(size=len(t)),83,850))
            tail*=np.exp(-6.91*t/t60)*fade(t/(pred*.71))
            tail*=.59/np.linalg.norm(tail)
            for p,g in zip([.001,.012,.021,.041,.053],[.29,.22,.18,.127,.116]):
                tail[round((p+U(0,.0039))*SR)]+=g
            output=signal.oaconvolve(tail.astype('f'),src)
            place(wet[:,k],output,round(pred*SR))
    return wet*.424

def use_ff(x,args):
    return subprocess.run([FF,'-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']+args,input=np.ascontiguousarray(x,dtype='<f4').tobytes(),capture_output=True,check=True).stderr.decode('utf8','ignore')

def loud(x):
    import re
    log=use_ff(x,['-af','ebur128=peak=true','-f','null','-']).split('Summary:')[-1]
    return [float(re.search(key+r':\s+([-+.0-9]+)',log).group(1)) for key in ('I','Peak','LRA')]

def shade(x):
    x=np.concatenate([x[-SR:],x])
    # 淡化木质乐器共用的 370Hz 填塞，提升风声与拨弦的空气感。
    y=filt(x,35,17200)
    def peaking(u,freq,db,q):
        w=TW*freq/SR; a=np.sin(w)/(2*q); g=10**(db/40)
        return signal.lfilter([1+a*g,-2*np.cos(w),1-a*g],[1+a/g,-2*np.cos(w),1-a/g],u,axis=0)
    y=peaking(y,362,-1.87,.72)
    y=peaking(y,4240,3.95,.46)
    return y[SR:].astype('f')

def export(x,name):
    use_ff(x,['-c:a','pcm_s24le',str(ROOT/name)])

def master(stems=False):
    wet=echo()
    parts={'music':shade(music),'ambience':shade(field*1.83),'actions':shade(fx*1.09),'room':shade(wet)}
    dry=sum(parts.values())
    energy=uniform_filter1d((dry**2).mean(axis=1),round(.21*SR),mode='wrap')
    gl=np.maximum(energy**.5/.069,1.)**(-.36)
    gl=uniform_filter1d(gl,round(.097*SR),mode='wrap')
    y=dry*gl[:,None]
    target=-15.0
    stats=loud(y)
    gain=10**((target-stats[0])/20)
    ceiling=.806
    maxp=maximum_filter1d(np.max(np.abs(y),axis=1),int(.025*SR),mode='wrap')
    for _ in range(4):
        safe=uniform_filter1d(np.minimum(1.,ceiling/np.maximum(1e-7,maxp*gain)),int(.018*SR),mode='wrap')
        x=y*(gain*safe[:,None])
        l,p,r=loud(x)
        print('LUFS,TP,LRA',l,p,r,'gain',gain,'GR dB',20*np.log10(safe.min()),flush=True)
        if abs(l-target)<.16 and p<=-1.45:break
        if p>-1.45:ceiling*=10**((-1.63-p)/20)
        gain*=10**((target-l)/20)
    assert np.isfinite(x).all() and np.max(np.abs(x))<.93
    export(x,'mix.wav')
    if stems:
        for name,z in parts.items():
            use_ff(z*(gl*gain*safe)[:,None],['-c:a','pcm_f32le',str(ROOT/(name+'.wav'))])
    db=lambda x:round(float(20*np.log10(max(x,1e-10))),3)
    stats={'duration':DUR,'sample_count':N,'cuts_sec':CUTS,'LUFS':l,'true_peak_db':p,'loudness_range':r,
           'stereo_corr':float(np.corrcoef(x.T)[0,1]),'seam_delta_db':db(abs(x[0]-x[-1]).max()),
           'rms_db_by_second':[db(rms(x[i:i+SR])) for i in range(0,N,SR)],
           'rms_db_by_source':{name:db(rms(z*(gl*gain*safe)[:,None])) for name,z in parts.items()}}
    print(stats)
    (ROOT/'levels.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':
    t0=time.time()
    write_score()
    print('score',time.time()-t0,flush=True)
    master(args.stems)
    print('done',time.time()-t0)
