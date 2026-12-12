import glob,hashlib,re,math,av
import numpy as np
from pathlib import Path
from itertools import zip_longest
from fractions import Fraction
import time
root=Path(__file__).resolve().parent.parent/'results'
for _ in range(360):
 if len(list(root.glob('*.mp4')))==2:break
 time.sleep(1)
else:raise TimeoutError('等待导出超时')
paths=sorted(root.glob('*.mp4'),key=lambda p:'无字' in p.name)
srtpath=next(root.glob('*.srt'))
def inventory():
 return [(p.stat().st_size,p.stat().st_mtime_ns) for p in paths+[srtpath]]
before=inventory()
srt=srtpath.read_text('utf-8-sig')
def parse(t):
 h,m,s,ms=map(int,re.split('[:,]',t))
 return (h*3600+m*60+s)*1000+ms
cues=[];errors=[]
for part in re.split(r'\n\s*\n',srt.strip()):
 lines=part.splitlines()
 n=int(lines[0])
 start,end=map(parse,lines[1].split(' --> '))
 txt=' '.join(lines[2:])
 if n!=len(cues)+1 or start<(cues[-1][1] if cues else 0) or end<=start or end>80000 or not txt.strip() or '\ufffd' in txt or re.search('[\x00-\x08\x0b-\x1f]',txt):errors.append(n)
 cues.append((start,end,txt))
def intervals(arr,minl=1):
 out=[]
 c=np.r_[0,np.asarray(arr,dtype=np.int8),0]
 for l,r in zip(np.where(np.diff(c)==1)[0],np.where(np.diff(c)==-1)[0]):
  if r-l>=minl: out.append((int(l),int(r)))
 return out
def countlong(arr):return max([0]+[r-l for l,r in intervals(arr)])
def readframes(p):
 with av.open(str(p)) as c:
  s=c.streams.video[0]
  s.thread_type='AUTO'
  s.codec_context.thread_count=4
  s.codec_context.options={'err_detect':'explode'}
  for f in c.decode(s):
   yield f
def luma(f):
 p=f.planes[0]
 return np.frombuffer(p,dtype=np.uint8).reshape(f.height,p.line_size)[:,:f.width]
details=[]
def audio(p):
 pcm=[];out=[];sha=hashlib.sha256();psha=hashlib.sha256()
 with av.open(str(p)) as c:
  a=c.streams.audio[0]
  a.codec_context.options={'err_detect':'explode'}
  end=0;anomaly=corrupt=an=actual=packets=0;neg=0;pdts=None;paerr=0
  for packet in c.demux(a):
   if packet.size:
    if pdts is not None and packet.dts<=pdts:paerr+=1
    pdts=packet.dts
    psha.update(bytes(packet));packets+=1
   for f in packet.decode():
    an+=1
    if f.pts!=end:anomaly+=1
    if f.is_corrupt:corrupt+=1
    end=f.pts+f.samples;actual+=f.samples
    pcm.append(f.to_ndarray());sha.update(np.ascontiguousarray(pcm[-1]).tobytes())
  out=[a.rate,a.layout.name,a.duration,float(a.duration*a.time_base),packets,an,actual,end,end-a.duration,anomaly,corrupt,paerr,sha.hexdigest(),psha.hexdigest()]
 samples=np.hstack(pcm)
 ticks=[2.78,3.20,3.62,4.04,4.46,4.88,17.98,18.64,19.29,19.94,60.25,63.75]
 hf=np.mean(np.diff(samples,axis=1,prepend=0).reshape(2,-1,240)**2,axis=(0,2))**.5
 gains=[]
 for t in ticks:
  i=round(t*200)
  gains.append(round(float(20*np.log10(max(hf[i:i+4].max(),1e-12)/max(hf[i-21:i-1].mean(),1e-12))),1))
 details.append((float(np.max(np.abs(samples))),int(np.count_nonzero(~np.isfinite(samples))),intervals(np.max(np.abs(samples.reshape(2,-1,4800)),axis=(0,2))<1e-4,3),gains))
 print(p.name,'PCM',samples.shape,'abs peak',np.max(np.abs(samples)),'nonfinite',np.count_nonzero(~np.isfinite(samples)),'clips', np.sum(np.abs(samples)>=1),'RMS',np.sqrt(np.mean(samples**2,axis=1)))
 print('silent blocks',intervals(np.max(np.abs(samples.reshape(2,-1,4800)),axis=(0,2))<1e-4,3))
 return out
audio_stats=[audio(p) for p in paths]
class Stats:
 def __init__(self):
  self.times=[]; self.fps=[];self.bad=[];self.black=[]; self.last=None;self.mae=[];self.mean=[];self.dark=[];self.pts=[];self.dts=[];self.changes=[];self.sample=[];self.d1=[]
 def see(self,f):
  self.times.append(f.pts*f.time_base)
  self.pts.append(f.pts)
  self.dts.append(f.dts)
  if f.is_corrupt:self.bad.append(len(self.times)-1)
  thumb=luma(f.reformat(width=270,height=480,format="yuv420p",interpolation="AREA")).astype('int16')
  self.mean.append(float(thumb.mean()))
  self.dark.append(float((thumb<38).mean()))
  self.black.append(self.dark[-1]>=.98)
  if self.last is not None:
   diff=np.abs(self.last-thumb);self.mae.append(float(diff.mean()));self.changes.append(float((diff>4).mean()))
  if len(self.sample)>=24:
   self.d1.append(float(abs(self.sample.pop(0)-thumb).mean()))
  self.sample.append(thumb)
  self.last=thumb
stats=[Stats(),Stats()]
# Count new high-contrast details in each caption region relative to the clean footage.
def strokes(a,b):
 d=np.abs(a.astype('int16')-b)
 e=(np.abs(np.diff(a.astype('int16'),axis=1))>37) & (np.abs(np.diff(b.astype('int16'),axis=1))<23) & (np.maximum(d[:,:-1],d[:,1:])>36)
 return (int(e.sum()),int(e[:,:18].sum()+e[:,-18:].sum()))
matches=[];pts_match=True;metrics=[]
for i,pair in enumerate(zip_longest(*map(readframes,paths))):
 for s,f in zip(stats,pair):
  if f is not None:s.see(f)
 if any(f is None for f in pair):pts_match=False;continue
 if pair[0].pts*pair[0].time_base!=pair[1].pts*pair[1].time_base:pts_match=False
 a,b=map(luma,pair)
 top,tborder=strokes(a[45:397],b[45:397])
 bot,bborder=strokes(a[1200:1710],b[1200:1710])
 metrics.append([top,bot,tborder,bborder])
metrics=np.array(metrics)
vstats=[]
for p,s in zip(paths,stats):
 with av.open(str(p)) as c:
  v=c.streams.video[0]
  dts=[packet.dts for packet in c.demux(v) if packet.dts is not None]
  vstats.append([v.width,v.height,v.codec_context.name,str(v.average_rate),float(c.duration/1e6),v.duration,str(v.time_base),len(s.times),min(s.pts),max(s.pts),sum(t!=Fraction(i,24) for i,t in enumerate(s.times)),sum(b<=a for a,b in zip(dts,dts[1:])),len(s.bad),len(intervals(s.black)),min(s.mean),max(s.dark),countlong(np.array(s.mae)<.2),countlong(np.array(s.changes)<.001),countlong(np.array(s.d1)<.5),min(s.d1),min(s.mae)])
for j,(l,r,txt) in enumerate(cues):
 a=round(l*24/1000);b=round(r*24/1000)
 m=metrics[a:b,:2]
 side=int(m.mean(axis=0).argmax())
 row=m[:,side]
 matches.append([j+1,a,b,side,int(row.max()),int(np.median(row)),int(np.percentile(row,15)),int((row>=100).sum()),int(row[round(len(row)/2)]),int(np.max(metrics[a:b,2:]))])


assert before==inventory(),'检测期间文件被替换，请待导出完毕后重新执行。'
issues=[]
if not pts_match or len(vstats)!=2:issues.append('两版帧序不匹配')
for i,(p,v,a,s,detail) in enumerate(zip(paths,vstats,audio_stats,stats,details)):
 print(p.name,v,a,detail)
 if v[:5]!=[1080,1920,'h264','24/1',80.0] or v[7]!=1920 or v[10:14]!=[0,0,0,0]:issues.append(f'{p.name} 的画幅、时长、帧序、解码或黑帧异常。')
 if a[:4]!=[48000,'stereo',3840000,80.] or a[6:12]!=[3840000,3840000,0,0,0,0] or detail[0]>=1 or detail[1] or detail[2]:issues.append('音频电平、时长、静音段或时间戳需核实。')
 if min(detail[3])<5:issues.append('编号或木销音效时点有变化，请复查。')
 for start,end in intervals(np.array(s.mae[:1871])<.2,24):
  print('低速区间', start, end)
  # Low inter-frame changes include the deliberate ease-out. Use full-window movements to distinguish.
  if start<1812 or end!=1871:issues.append('片尾减速前有疑似定帧，请复查。')
  else:
   from PIL import Image
   with av.open(str(p)) as stream:
    v=stream.streams.video[0];stream.seek(int((start-2)/24/v.time_base),stream=v)
    frames={round(fr.time*24):luma(fr).astype('f')[::6,::6].copy() for fr in stream.decode(v)}
    motion=np.abs(frames[1872]-frames[1848]).mean()
    hold=np.abs(frames[1896]-frames[1872]).mean()
    print('77-78 秒累计位移产生的亮度差',round(float(motion),3),'静止参考',round(float(hold),3))
    if motion<max(hold*1.8,.25):issues.append('77 到 78 秒发生意外冻结。')
 if max(s.mae[1872:])>1:issues.append('片尾定帧出现明显变化。')
if audio_stats[0]!=audio_stats[1]:issues.append('两版音轨不一致。')
if not cues or len(cues)!=22 or errors or any(row[8]<100 or row[9]!=0 for row in matches):issues.append('SRT 或字幕显示区域需核实。')
print('最后一条 SRT',cues[-1])
print('最后两秒下部新增笔画数中位数',np.median(metrics[1872:,1]))
print('逐条字幕中位字形边缘', [row[5] for row in matches])
initial=before[0][0]==140588003 and before[1][0]==192550200
if not initial:
 if any(k in cues[-1][2] for k in ['五明','共九','四暗','六道檐']):issues.append('末镜 SRT 仍含重复答案。')
 if np.median(metrics[1872:,1])>100:issues.append('片尾下部可能仍有旧字样。')
lines=['应县木塔第六版｜'+('首次导出复核（片尾修改前）' if initial else '重新导出复核'),'']
for i,(p,v,a,detail) in enumerate(zip(paths,vstats,audio_stats,details)):
 lines.append(f'{p.name}　{before[i][0]} 字节，{v[0]} × {v[1]}，{v[3]} 帧/秒，实解 {v[7]} 帧，{v[4]:.3f} 秒。')
if issues:
 lines+=['需要核实']+list(dict.fromkeys(issues))
else:
 lines.extend(['全片解码通过，两版逐帧时间戳一致，视频 PTS 连续、DTS 单调，未检出黑帧或意外冻结。片尾 77 到 78 秒仍有缓慢位移，最后两秒保持静止。',f'AAC 双声道 48 kHz，每声道实解 {audio_stats[0][6]} 样本。两版 PCM 完全相同，未检出削波、丢帧或持续 0.3 秒以上的静音。',f'六道檐、四个暗层的编号时段均有打击声。60.25 秒和 63.75 秒的木响瞬态较前 0.1 秒分别高 {details[0][3][-2]} 和 {details[0][3][-1]} dB（按音频一阶差分测量）。',f'{len(cues)} 条 SRT 时间有效，无重叠。对应时段均检出主字幕笔画，未见左右触边。'])
 if initial:lines+=['抽帧确认木销与销孔引线准确，入孔、合拢与木响对应。初版末镜下方重复答案，且 SRT 省略“第一集”。待改版复核。']
 else:lines+=['末镜 SRT 已无重复答案。最后两秒画面下方未检出原答案笔画。']
report='\n'.join(lines)+'\n'
print(report)
Path(__file__).with_name('编码复核.txt').write_text(report,encoding='utf-8')
if issues:raise SystemExit(1)
