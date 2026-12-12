"""将同一套镜头输出带字与无字文件。可按秒段单独抽查。使用同一个 24 fps 时基。"""
from cinema import *
import av
from fractions import Fraction
from subprocess import Popen, PIPE
from contextlib import ExitStack
from argparse import ArgumentParser
authors='marroyo12 (CC BY 2.0), Charlie fong (CC BY-SA 4.0)'
credit='摄影改编 · '+authors+' | https://commons.wikimedia.org/wiki/File:DSF9361-18_(24674014287).jpg | https://commons.wikimedia.org/wiki/File:Pagoda_of_Fogong_Temple_at_Dust.jpg | 结构示意 · Shi et al. https://doi.org/10.3390/buildings14051472 | 影片 CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/'
def encoder(dst,start,end,preview):
    dst.parent.mkdir(exist_ok=True,parents=True)
    fmt="scale=%d:%d:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv444p," % ((540,960) if preview else (1080,1920))
    grade="vignette=angle=0.335:eval=init:dither=1,unsharp=5:5:0.26:3:3:0,eq=saturation=0.962,noise=c0s=3:c0f=t+u:c0_seed=1056,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    argv=[FF,'-y','-hide_banner','-nostdin','-loglevel','error','-xerror','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','pipe:0','-ss','%.10f'%((start-1)/24),'-t','%.10f'%((end+1-start)/24),'-i',str(R/'sound/mix.wav'),'-map','0:v:0','-map','1:a:0','-vf',fmt+grade,'-c:v','libx264','-threads','3','-preset','fast' if preview else 'medium','-crf','17' if preview else '15','-g','48','-profile:v','high','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title=拆开山西 · 应县木塔｜六道檐，几层塔？','-metadata','comment='+credit,'-metadata','copyright=CC BY-SA 4.0','-metadata','artist=拆开山西','-f','mp4',str(dst)]
    return Popen(argv,stdin=PIPE)
def verify(dst,start,end,preview):
    with av.open(str(dst)) as stream:
        v=stream.streams.video[0];a=stream.streams.audio[0]
        assert v.frames==end+1-start and v.average_rate==24
        assert (v.width,v.height)==((540,960) if preview else (1080,1920))
        assert abs(float(a.time_base*a.duration)-v.frames/24.)<.022
        print(dst.name,v.frames,v.width,v.height,v.average_rate,'fps',a.rate,'Hz',dst.stat().st_size,flush=True)
def cut(start,end,preview,outputs):
    procs=[];t=time.perf_counter()
    try:
        for dest,title in outputs:
            tmp=dest.parent/('.'+dest.stem+'.tmp.mp4')
            pr=encoder(tmp,start,end,preview)
            procs.append((pr,dest,tmp,title))
        for f in range(start,end+1):
            im=color(shot(f),f)
            for proc,dest,tmp,title in procs:
                proc.stdin.write((letters(im,f) if title else im).tobytes())
            if f%36==0:print('f',f,round(time.perf_counter()-t,1),flush=True)
        for proc,_,_,_ in procs:proc.stdin.close()
        for proc,dest,tmp,title in procs:
            assert proc.wait()==0
            verify(tmp,start,end,preview)
            tmp.replace(dest)
    finally:
        for pr,_,_,_ in procs:
            if pr.poll() is None:pr.terminate();pr.wait()
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--review',nargs=3,metavar=('id','first','last'))
    p.add_argument('--final',action='store_true')
    p.add_argument('--text',action='store_true')
    p.add_argument('--clean',action='store_true')
    arg=p.parse_args()
    if arg.review:
        k,a,b=arg.review;cut(int(a),int(b),True,[(R/'shots'/'reviews'/(k+'.mp4'),True)])
    if arg.final or arg.text or arg.clean:
        out=[]
        if arg.final or arg.text:out.append((MASTER,True))
        if arg.final or arg.clean:out.append((CLEAN,False))
        cut(1,768,False,out)
