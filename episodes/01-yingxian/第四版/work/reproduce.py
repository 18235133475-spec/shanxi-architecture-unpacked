"""应县木塔第四版，Blender 4.5 LTS，macOS。请先完整解压源包。

请在新建的默认常规场景运行，原有工程会被拒绝。两种入口任选一种。
  1. 在 Scripting 的文本编辑器从磁盘打开 work/reproduce.py，点运行。
     默认只重建。要同时补齐动画帧，先把下方 RENDER 的默认值 False 改为 True。
  2. 在 Blender Python 控制台运行下面这一行，先换成自己的完整路径。
     import runpy; result=runpy.run_path('/完整路径/第四版/work/reproduce.py',run_name='__main__',init_globals={'RENDER':True})

每次生成新的 03_Blender工程/应县木塔_第四版_重建_时间戳.blend，起始视图为第 221 帧。
可改 FIRST、LAST 只渲某段。重建和渲染记录保存在 07_研究与迭代报告/重建_时间戳。
请在独立解压目录内运行，期间不要改动工程。根目录放置 STOP 文件可在一帧完成后暂停。
续渲时移走 STOP，另开空白会话，用同一目录重跑。已完成的 PNG 不会被覆盖。
若模型、灯光或动画改动，请先另存旧 render 目录，避免混用不同版本的帧。

时间线共 768 帧，24 fps。仅 0097–0750 需要三维渲染。首尾实景、背景、声音、
片中文字与最终调色在工程外完成。请按仓库复现指南准备 compose 和 materials 输入。
654 张 RGBA 帧齐备后，在 01-yingxian 目录用普通 Python 分别执行
python3 第五版/code/clean.py 和 python3 第六版/code/release6.py。
它们会更新 results 中同名成片，执行前请另存需要保留的版本。
"""
from datetime import datetime
from pathlib import Path
import os
import shutil
import struct
import sys
import traceback
import zlib

import bpy

RENDER = globals().get("RENDER", False)
FIRST = globals().get("FIRST", 97)
LAST = globals().get("LAST", 750)
CUTS = {1, 312, 313, 420, 421, 504, 505, 600, 601, 672, 673, 768}


def project_root():
    text = getattr(bpy.context.space_data, 'text', None)
    for name in (globals().get('__file__', ''), getattr(text, 'filepath', '')):
        if name:
            p = Path(bpy.path.abspath(name)).resolve()
            if p.is_file() and (p.parents[1] / 'code' / 'director.py').is_file():
                return p.parents[1]
    raise RuntimeError('请完整解压工程，从磁盘打开 work/reproduce.py。')


def check_blank():
    scene = bpy.context.scene
    objects = list(bpy.data.objects)
    startup = (not bpy.data.filepath and len(bpy.data.scenes) == 1
               and len(scene.objects) == len(objects) and len(bpy.data.collections) <= 1
               and not bpy.data.libraries and not bpy.data.actions
               and not scene.sequence_editor and not scene.get('TS1056')
               and all(not o.modifiers and not o.constraints and not o.parent for o in objects))
    if objects:
        startup = startup and sorted(o.type for o in objects) == ['CAMERA', 'LIGHT', 'MESH']
        if startup:
            cube = next(o for o in objects if o.type == 'MESH')
            startup = (cube.name in ('Cube', '立方体') and cube.mode == 'OBJECT'
                       and len(cube.data.vertices) == 8 and len(cube.data.polygons) == 6
                       and cube.location.length < 1e-6 and all(abs(v) < 1e-6 for v in cube.rotation_euler)
                       and tuple(cube.scale) == (1., 1., 1.)
                       and all(abs(abs(a)-1) < 1e-5 for v in cube.data.vertices for a in v.co))
    if not startup:
        raise RuntimeError('只允许在新建、未编辑的默认常规场景或空白场景中运行。')
    return scene


def valid_png(path):
    """核对已存在帧的尺寸、通道、块长度与 CRC，避免把写到一半的文件当作成品。"""
    with path.open('rb') as fp:
        if fp.read(8) != b'\x89PNG\r\n\x1a\n':
            return False
        data = False
        first = True
        while True:
            head = fp.read(8)
            if len(head) != 8:
                return False
            n, kind = struct.unpack('>I4s', head)
            if n > 64 * 1024**2:
                return False
            chunk = fp.read(n)
            if len(chunk) != n or fp.read(4) != struct.pack('>I', zlib.crc32(chunk, zlib.crc32(kind))):
                return False
            if first and (kind != b'IHDR' or n != 13 or
                          chunk[:10] != struct.pack('>IIBB', 1080, 1920, 8, 6)):
                return False
            first = False
            data |= kind == b'IDAT' and n > 0
            if kind == b'IEND':
                return data and n == 0 and not fp.read(1)


def setup(scene, camera, director, photo, common):
    photo.settings(scene, 1080, 12)
    scene.camera = camera
    scene.frame_start, scene.frame_end = 1, 768
    r = scene.render
    r.resolution_y = 1920
    r.image_settings.color_mode = 'RGBA'
    r.filepath = '//../render/'
    r.use_overwrite = False
    r.use_persistent_data = False
    r.motion_blur_shutter = .35
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_min_samples = 6
    scene.cycles.adaptive_threshold = .045

    def key(owner, name, f):
        if owner.bl_rna.properties[name].is_animatable:
            owner.keyframe_insert(data_path=name, frame=f)

    for f in (1, 312, 313, 672, 673, 768):
        director.prepare(scene, f)
        scene.cycles.samples = 12 if 313 <= f <= 672 else 10
        key(scene.cycles, 'samples', f)
        key(r, 'film_transparent', f)
        key(scene.view_settings, 'exposure', f)
        for k in ('site', 'base'):
            key(common.cols[k], 'hide_render', f)
    for a, b in ((1,312), (313,420), (421,504), (505,600), (601,672), (673,768)):
        for f in (a, a+1, b-1, b):
            r.use_motion_blur = f not in CUTS
            key(r, 'use_motion_blur', f)
    scene['说明'] = '第四版竖幅。0097–0750 是三维镜头，外景带透明通道，实景与声音在 code/cut.py 最后合成。'
    scene['主尺度'] = 'Shi et al. 2024, Buildings 14, 1472 · 表 1/2 · CC BY 4.0 · 八面均值。'
    scene['材质来源'] = 'Poly Haven · CC0。纹理及色彩为近似表现。'
    scene['审片位置'] = '97 全塔　221 分层　370 暗层　463 风铎　599 斗拱　617 木销　750 归位'
    prepare(scene, director, 221)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                sp = area.spaces.active
                sp.camera = camera
                sp.clip_end = 1500.
                sp.overlay.show_overlays = False
                sp.region_3d.view_perspective = 'CAMERA'
                sp.region_3d.view_camera_zoom = -5.
                sp.shading.type = 'SOLID'
                sp.shading.color_type = 'MATERIAL'
                sp.shading.show_cavity = True
    if bpy.context.window and 'Layout' in bpy.data.workspaces:
        bpy.context.window.workspace = bpy.data.workspaces['Layout']
    bpy.context.view_layer.update()


def prepare(scene, director, f):
    scene.frame_set(f)
    director.prepare(scene, f)
    scene.cycles.samples = 12 if 313 <= f <= 672 else 10
    scene.render.use_motion_blur = f not in CUTS


def pack_assets(root):
    for image in bpy.data.images:
        if image.source != 'FILE' or not image.filepath or image.packed_file:
            continue
        p = Path(bpy.path.abspath(image.filepath)).resolve()
        if p.parent != (root / 'assets').resolve() or not p.is_file():
            raise RuntimeError('工程含未核实的外部图像 ' + str(p))
        image.pack()
        if not image.packed_file or image.packed_file.size != p.stat().st_size:
            raise RuntimeError('贴图内嵌失败 ' + p.name)
        image.filepath_raw = '//../assets/' + p.name


def frames(root, scene, director, saved, log):
    dest = root / 'render'
    dest.mkdir(exist_ok=True)
    state = iter(range(FIRST, LAST+1))
    log('仅补缺帧', FIRST, LAST, '请勿在渲染中编辑场景或切换工作文件')
    # 使用 Blender 当前配置的 Cycles 设备，不更改全局偏好。
    pref = bpy.context.preferences.addons['cycles'].preferences
    if pref.compute_device_type == 'NONE' or not any(d.use and d.type != 'CPU' for d in pref.devices):
        scene.cycles.device = 'CPU'
        log('未发现启用的 GPU，使用 CPU。若需要 Metal，请在偏好设置中启用后重跑。')
    scene.render.use_persistent_data = True

    def finish():
        scene.render.use_persistent_data = False
        scene.render.filepath = '//../render/'
        prepare(scene, director, 221)

    def one():
        if bpy.data.filepath != str(saved) or bpy.context.scene != scene:
            log('工程已切换，停止续渲。')
            return None
        try:
            for f in state:
                if (root/'STOP').exists() or shutil.disk_usage(dest).free < 3 * 1024**3:
                    log('暂停，发现 STOP 或可用空间低于 3 GiB。')
                    finish()
                    return None
                target = dest / f'{f:04d}.png'
                if target.exists():
                    if not valid_png(target):
                        raise RuntimeError(f'已有文件无效，请手动移走后再运行 {target}')
                    continue
                prepare(scene, director, f)
                bpy.context.view_layer.update()
                tmp = dest / f'.{f:04d}.{saved.stem}.partial.png'
                if tmp.exists():
                    raise FileExistsError(tmp)
                scene.render.filepath = str(tmp)
                log('开始', f, scene.cycles.samples, 'spp')
                result = bpy.ops.render.render(write_still=True, scene=scene.name)
                if 'FINISHED' not in result or not tmp.exists() or not valid_png(tmp):
                    raise RuntimeError(f'渲染中断或输出无效 {tmp}')
                # 在同一目录原子地发布文件，已有同名帧时绝不替换。
                os.link(tmp, target)
                tmp.unlink()
                log('完成', f)
                return .08
            finish()
            log('指定区间已齐备', FIRST, LAST)
        except Exception:
            log(traceback.format_exc())
            finish()
            raise
        return None
    bpy.app.timers.register(one, first_interval=.5)


def main():
    if type(RENDER) is not bool or not (type(FIRST) is type(LAST) is int and 97 <= FIRST <= LAST <= 750):
        raise ValueError('RENDER 应为 True 或 False，帧号需满足 97 ≤ FIRST ≤ LAST ≤ 750。')
    root = project_root()
    scene = check_blank()
    code = root/'code'
    assets = ('concrete_floor_worn_02_diff_1k.jpg', 'grey_plaster_02_diff_1k.jpg',
              'kiara_2_sunrise_4k.hdr', 'plaster_grey_04_diff_1k.jpg',
              'red_plaster_weathered_diff_2k.jpg', 'rough_wood_diff_2k.jpg',
              'rough_wood_disp_2k.jpg', 'rough_wood_rough_2k.jpg')
    for asset in assets:
        if not (root/'assets'/asset).is_file():
            raise FileNotFoundError(root/'assets'/asset)
    if len(list((root/'01_参考资料'/'测绘图纸').glob('02_*.csv'))) != 1:
        raise FileNotFoundError('01_参考资料/测绘图纸 目录内应有且只有一个 02_*.csv 尺度表。')
    for name in (p.stem for p in code.glob('*.py')):
        if name in sys.modules:
            raise RuntimeError(f'会话已加载同名模块 {name}，请另开干净的 Blender 会话。')
    run_id = '重建_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    report = root / '07_研究与迭代报告' / run_id
    report.mkdir(parents=True, exist_ok=False)
    project = root / '03_Blender工程' / ('应县木塔_第四版_' + run_id + '.blend')
    project.parent.mkdir(parents=True, exist_ok=True)
    if project.exists():
        raise FileExistsError(project)
    sys.path.insert(0, str(code))
    try:
        import stage
        stage.LOG = report/'重建日志.txt'
        stage.assembly(scene)
        import director, photo, common, study
        camera, _ = director.make(scene)
        # 将构件清单写在本轮私有目录，保留源包原有清单。
        study.ROOT = report
        (report/'07_研究与迭代报告').mkdir()
        study.make()
        study.skeleton(scene)
        setup(scene, camera, director, photo, common)
        pack_assets(root)
        result = bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True, relative_remap=False)
        if 'FINISHED' not in result or not project.is_file() or project.stat().st_size == 0:
            raise RuntimeError('未能保存重建工程')
        stage.log('工程已保存', project.name, project.stat().st_size)
        print('工程已保存', project)
        if RENDER:
            frames(root, scene, director, project, stage.log)
    except Exception:
        with (report/'重建日志.txt').open('a', encoding='utf-8') as log:
            print(traceback.format_exc(), file=log)
        raise
    finally:
        sys.path.remove(str(code))


if __name__ == '__main__':
    main()
