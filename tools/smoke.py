"""Offline checks for the production sources. --media samples the final timeline in memory."""
from pathlib import Path
import json,sys,re
ep=Path(__file__).resolve().parents[1]/'episodes'/'01-yingxian'
sources=list(ep.rglob('*.py'))
for f in sources:compile(f.read_bytes(),str(f),'exec')
poses=json.loads((ep/'第六版/work/path.json').read_text())
assert all(len(poses[n+f'{i:03}']['pose'])==9 for n,total in [('in',73),('out',49)] for i in range(total))
srt=(ep/'edit/ep01.zh-Hans.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
assert len(srt)==22 and '共九层' in srt[-2] and '共九层' not in srt[-1]
def frameidx(txt):
    h,m,s,ms=map(int,re.split('[:,]',txt))
    return round((h*3600+m*60+s+ms/1000)*24)
last=0
for j,sub in enumerate(srt,1):
    lines=sub.splitlines()
    start,end=map(frameidx,lines[1].split(' --> '))
    assert j==int(lines[0]) and last<=start<end<=1920
    last=end
assert last==1920
print(len(sources),'scripts, 122 path samples, 22 subtitles OK')
if '--media' in sys.argv:
    sys.path.insert(0,str(ep/'第六版/code'))
    from image6 import grade,Pictures,WORK
    from kinetic import graphic
    assert {p.stem for p in (WORK/'flight').glob('*.png')}=={n+f'{i:03}' for n,r in [('in',range(1,73)),('out',range(48))] for i in r}
    p=Pictures()
    assert p.v.frames==1680 and 'Charlie fong' in p.reader.metadata['comment']
    for n in [12,512,635,644,680,705,708,906,942,948,1446,1530,1752,1919]:
        img=graphic(grade(n,p).copy(),n)
        assert img.size==(1080,1920) and img.mode=='RGB'
    print('14 composited frames OK')
