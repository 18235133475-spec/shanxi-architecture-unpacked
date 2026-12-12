from pathlib import Path
from compression import zstd
from struct import unpack
from collections import Counter
import sys
f=Path(sys.argv[1]) if len(sys.argv)>1 else next(Path('.').glob('03*/*.blend'))
from hashlib import sha256
expected={sha256(Path(p).read_bytes()).digest():p for p in Path('assets').iterdir() if p.is_file() and p.suffix in ('.hdr','.jpg')}
assert len(expected)==8
seen=set()
n=Counter()
s=[]
with zstd.open(f,'rb') as data:
    h=data.read(12)
    assert h==b'BLENDER-v405'
    while True:
        raw=data.read(24)
        if not raw:break
        code,size,pointer,sdna,qty=unpack('<4sIQII',raw)
        kind=code.rstrip(b'\0').decode('ascii')
        n[kind]+=1
        chunk=data.read(size)
        assert len(chunk)==size
        if size>120000 and any(0<=size-path.stat().st_size<8 for path in expected.values()):
            for pad in (0,1,2,3,4,5,6,7):
                digest=sha256(chunk[:size-pad]).digest()
                if digest in expected:seen.add(expected[digest]);break
        if kind=='SC':s.append(chunk[42:106].split(b'\x00')[0].decode('utf8'))
    assert n['ENDB']==1 and n['DNA1']==1 and n['GLOB']==1
    print(f,'完整',h,'场景',s, {k:n[k] for k in ['OB','ME','CA','AC','MA']})
if len(sys.argv)==1:
    assert len(s)==3 and '佛宫寺 · 释迦塔' in s and n['CA']>=3
    doc=next(Path('.').glob('07*'))/'工程文件校验.txt'
    with doc.open('w') as fo:
        print('Zstandard 解压通过。Blender 4.5 工程块包含完整的全局设置、结构定义和文件结束标记。',file=fo)
        print('场景',*s,sep='　',file=fo)
        for k,t in [('OB','对象'),('ME','网格数据'),('CA','相机数据'),('AC','动作'),('MA','材质')]:print(t,n[k],file=fo)

    print('已核验的内嵌贴图',sorted(seen))
    with doc.open('a') as stream:
        print('与外部素材逐字节匹配的内嵌图像',len(seen),file=stream)
        for item in sorted(seen):print(item,file=stream)
    assert len(seen)==8
