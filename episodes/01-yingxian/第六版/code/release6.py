"""Export both versions from one timeline. All numbers are zero-based."""
from image6 import *
from kinetic import graphic,subtitle
import subprocess,imageio_ffmpeg as enc
def export():
    WORK.mkdir(exist_ok=True);B.mkdir(exist_ok=True)
    p=Pictures()
    assert p.v.frames==1680
    start=time.monotonic()
    jobs=[]
    for dest in (CLEAN,MAIN):
        tmp=WORK/('clean.mp4' if dest==CLEAN else 'screen.mp4')
        args=[enc.get_ffmpeg_exe(),'-y','-loglevel','error','-xerror','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','pipe:0','-i',str(ROOT/'sound/mix.wav'),'-map','0:v:0','-map','1:a:0','-vf','scale=1080:1920:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-threads','3','-crf','16' if dest==MAIN else '15','-profile:v','high','-g','48','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title=拆解山西古建 · 第一集｜应县木塔'+(' · 无字' if dest==CLEAN else ''),'-metadata','comment='+p.reader.metadata['comment'],'-metadata','copyright=CC BY-SA 4.0','-metadata','artist=拆解山西古建',str(tmp)]
        jobs.append((subprocess.Popen(args,stdin=subprocess.PIPE),dest,tmp))
    try:
        for i in range(N):
            im=grade(i,p)
            jobs[0][0].stdin.write(im.tobytes())
            jobs[1][0].stdin.write(graphic(im.copy(),i).tobytes())
            if i%96==0:print(i,round(time.monotonic()-start,2),flush=True)
    finally:
        for proc,dest,tmp in jobs:
            try:proc.stdin.close()
            except BrokenPipeError:pass
        assert [proc.wait() for proc,_,_ in jobs]==[0,0]
    subtitle()
    for proc,dest,tmp in jobs:
        with av.open(str(tmp)) as a:
            assert a.streams.video[0].frames==N and a.streams.audio[0].rate==48000
            assert 'Charlie fong' in a.metadata.get('comment','')
        tmp.replace(dest);print(dest,dest.stat().st_size,flush=True)
    print('finished in',round(time.monotonic()-start,2))
if __name__=='__main__':export()
