"""Restore a selected part of the episode from its pinned public release. Stdlib only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / 'episodes' / '01-yingxian'
RELEASE = 'https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/'
FILES = json.loads((EP/'assets.json').read_text(encoding='utf-8'))['files']
GROUPS = {
    'watch': ['ep01-yingxian.mp4'],
    'edit': ['ep01-clean.mp4', 'ep01-edit.zip'],
    'model': ['ep01-yingxian.blend'],
    'compose': ['ep01-base-v5.mp4', 'ep01-composite.zip'],
    'materials': ['ep01-materials.zip'],
    'frames': [f'ep01-render-{i:02}.zip' for i in range(1,7)]
}
DEST = {'ep01-base-v5.mp4':'第五版/results/应县木塔_第五版_70秒无字版.mp4',
        'ep01-yingxian.blend':'第四版/03_Blender工程/应县木塔_第四版_竖屏结构.blend'}

def sha(f):
    h=hashlib.sha256()
    while block:=f.read(1<<20):h.update(block)
    return h.hexdigest()

def check(path,info):
    if not path.is_file() or path.stat().st_size!=info['bytes']:
        raise ValueError(f'缺失或文件大小不符，请检查 {path}')
    with path.open('rb') as fp:
        if sha(fp)!=info['sha256']:raise ValueError(f'SHA-256 不匹配 {path}')

def check_path(name):
    target=EP/name
    if not (target.resolve()).is_relative_to(EP.resolve()) or '..' in Path(name).parts:
        raise ValueError('拒绝越界路径')
    if target.is_symlink():raise ValueError(f'拒绝软链接 {target}')
    return target

def put(reader,target):
    if target.exists():
        with target.open('rb') as old:
            if sha(old)!=sha(reader): raise FileExistsError(f'已有内容不同，请先另存 {target}')
        return
    target.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as d:
        staged=Path(d)/'new'
        with staged.open('xb') as f:shutil.copyfileobj(reader,f,1<<20)
        os.link(staged,target)

def run():
    parser=argparse.ArgumentParser(description='应县木塔公开素材校验与按需恢复，不覆盖不同内容。')
    parser.add_argument('group',choices=GROUPS)
    parser.add_argument('--source',type=Path,default=ROOT/'downloads',help='发布文件所在的本地文件夹')
    parser.add_argument('--fetch',action='store_true',help='下载缺少的文件到本地文件夹')
    parser.add_argument('--verify-only',action='store_true',help='只核对发布文件，不写入工程')
    args=parser.parse_args()
    for name in GROUPS[args.group]:
        info=FILES[name]
        p=args.source/name
        if not p.exists() and args.fetch:
            p.parent.mkdir(parents=True,exist_ok=True)
            print('下载',name,info['bytes'],'bytes',flush=True)
            with tempfile.TemporaryDirectory(dir=p.parent) as d:
                stage=Path(d)/name
                with urllib.request.urlopen(RELEASE+name,timeout=120) as src, stage.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1<<20)
                check(stage,info)
                os.link(stage,p)
        check(p,info)
        print('SHA-256 OK',name,flush=True)
        if args.verify_only or args.group in ('watch','edit'):continue
        if name in DEST:
            with p.open('rb') as src:put(src,check_path(DEST[name]))
        else:
            with zipfile.ZipFile(p) as z:
                for item in z.infolist():
                    if item.is_dir() or item.filename.startswith('credits/'):continue
                    with z.open(item) as src:put(src,check_path(item.filename))
    print('完成',args.group)
if __name__=='__main__':run()
