from sequence5 import *
import os,sys,time,subprocess,shutil
sys.path.insert(0,str(BASE/'code'))
import cinema as src
from cut import credit
from PIL import Image,ImageOps
from functools import lru_cache
import av
from motion import tween
@lru_cache(5)
def native(f):
    return src.color(src.shot(f),f)
def source(f):
    a=int(f);t=f-a
    if t<.001:return native(a)
    if t>.999:return native(a+1)
    if a<45:
        # continuous motion of the opening photograph
        return src.color(src.shot(f),f)
    if 45<=a<96:return src.color(src.shot(f),f)
    if 313<=a<420 or 520<=a<=583 or 601<=a<=669:
        return tween(native(a),native(a+1),t,14 if a>=601 else 8)
    if 235<=a<=312 or 97<=a<=223 or 673<=a<=749:
        return native(round(f))
    return Image.blend(native(a),native(a+1),t)
def frame(t):
    f,z,x,y=framing(t)
    im=source(f)
    if z>1.000001:
        x0=x*(1-1/z);y0=y*(1-1/z)
        im=im.resize((1080,1920),Image.Resampling.LANCZOS,(x0,y0,x0+1080/z,y0+1920/z))
    if 26.5<=t<34.5:
        im=im.point([round(i+min(9,i*.22)*max(.0,1-i/185)) for i in range(256)]*3)
    return im
def clean():
    B.mkdir(exist_ok=True);WORK.mkdir(exist_ok=True)
    tmp=WORK/'no_titles.mp4'
    fmt="scale=1080:1920:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv444p,"
    grade="vignette=angle=0.306:eval=init:dither=1,unsharp=5:5:0.31:3:3:0,eq=saturation=0.975,noise=c0s=2:c0f=t+u:c0_seed=1056,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    argv=[src.FF,'-y','-hide_banner','-nostdin','-loglevel','error','-xerror','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','pipe:0','-i',str(ROOT/'sound/mix.wav'),'-map','0:v:0','-map','1:a:0','-vf',fmt+grade,'-c:v','libx264','-threads','4','-preset','fast','-crf','13','-g','48','-profile:v','high','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title=拆开山西 · 应县木塔｜六道檐，几层塔？· 导演版·无字','-metadata','comment='+credit,'-metadata','copyright=CC BY-SA 4.0','-metadata','artist=拆开山西',str(tmp)]
    proc=subprocess.Popen(argv,stdin=subprocess.PIPE)
    start=time.monotonic()
    try:
        for j in range(N):
            im=frame(j/24)
            proc.stdin.write(im.tobytes())
            if j%72==0:print(j,round(time.monotonic()-start,1),flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait()==0
    with av.open(str(tmp)) as a:assert a.streams.video[0].frames==N
    tmp.replace(CLEAN)
    print(CLEAN,CLEAN.stat().st_size,flush=True)
if __name__=='__main__':clean()
