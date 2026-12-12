# 复现第一集

不改镜头时，[发布页](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/tag/ep01-v1.0.0) 可以直接下载带字版、无字版和后期包。只看三维模型请下载 `ep01-yingxian.blend`，用 Blender 4.5 LTS 打开，素材已内嵌。第 221 帧看五明四暗，370 看暗层，463 看风铎，590 看斗拱，632 看木销。透明背景留给后期摄影合成。

## 用已有机位重新出片

制作分支包含 Python 脚本。大文件另放在同一仓库的 Releases。下面以 macOS/Linux 和全新目录为例。在本次制作环境中使用了 Python 3.14.10，依赖版本记录在 requirements.txt。其他 Python 与硬件组合可能产生编码差异。

```bash
git clone --branch ep01-production --single-branch https://github.com/18235133475-spec/shanxi-architecture-unpacked.git
cd shanxi-architecture-unpacked
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tools/smoke.py
python3 tools/assets.py compose --fetch
python3 tools/smoke.py --media
python3 episodes/01-yingxian/第六版/code/release6.py
python3 episodes/01-yingxian/第六版/work/复核.py
```

这条路径只需要 442.1 MB 输入。全新副本另需空间容纳解包、依赖和输出。两条 MP4 和 SRT 会写入 `episodes/01-yingxian/第六版/results/`，同名旧成片会被替换。复核脚本针对本集 80 秒双版本编写，目录中只放这两条 MP4。时长或镜头有意改变后，同步更新复核条件并手动看片。

如果浏览器已下载好文件，可把它们放到仓库根目录 `downloads/`，去掉 `--fetch`。也可用 `--source /你的下载目录` 指定目录。安装器先比对大小和 SHA-256，遇到内容不同的目标文件停止。下载文件不自动删除。若下载中断或校验失败，先把有问题的文件移出下载目录，重新下载对应文件。想只校验可以加 `--verify-only`。

| assets.py 参数 | 下载内容与用途 |
| --- | --- |
| watch | 带字成片，保存在下载目录 |
| edit | 无字版与后期包，保存在下载目录。手工解压后使用四条同起点的独立分轨，静音原片，勿再叠加总混音 |
| model | 打包纹理的 Blender 文件，放进第四版的 03_Blender工程 |
| compose | 第五版 70 秒无字底片，第六版 120 张过渡帧、总混音、字体和航拍照 |
| materials | 第四版所需的八项材质、环境光、仰拍照，以及第五版配乐 |
| frames | 六包共 654 张第四版 RGBA 序列帧，可免去主体重新渲染 |

## 更换底片，或从参数开始

1. **用 654 张帧重新剪。** 先恢复 compose、materials 和 frames。请在副本中执行 `python3 episodes/01-yingxian/第五版/code/clean.py`，它会替换第五版底片。之后按上面的流程从媒体测试开始继续。不得把第六版无字片误作第五版底片，两者时间不同。照片署名取自底片的 comment，勿在中转时丢弃。
2. **重建三维模型。** 只做建模恢复 materials 即可。在独立副本中启动 Blender 4.5 LTS，创建新的常规场景，用 Scripting 从磁盘打开 `第四版/work/reproduce.py` 运行。默认只重建。渲染前设置 RENDER、FIRST 和 LAST，先测试少量帧。初次渲染可跳过 frames 下载。已有帧会按完整性跳过，若改变机位要另存旧 render 文件夹。此项目主要在 macOS 上制作，stage.py 使用 Unix 的 resource 模块。首次恢复路径未在其他操作系统完整测试。
3. **补拍进出暗层。** 准备已打包模型的独立副本。以下仅适用于有 Metal 的原制作环境。进入 `episodes/01-yingxian/第六版/`，先另存旧 work/flight、work/finish 和 work/camera.queue。依次用普通 Python 执行 `python3 code/path6.py`、`python3 work/geom6/extract.py`、`python3 work/geom6/clearance.py`。再运行 `python3 code/queue6.py flight 720 5`。在 Blender 主场景打开模型，执行 `import runpy` 和 `runpy.run_path('/完整路径/第六版/code/shoot.py')`。脚本建立临时相机，并在本次会话改变渲染设备。看到 work/flight.log 中 batch finished、确认齐帧后，在普通终端执行 `touch work/finish`，等到 camera closed 后关闭临时会话。路径数据包含端点 122 个采样，输出 in001–072 和 out000–047 共 120 个文件。最终时间线的端点用旧镜头衔接。

## 复用音轨

普通 Python 执行 `python3 episodes/01-yingxian/第六版/sound/score.py --stems` 会重写混音、响度报告和音乐、环境、动作、空间四条 WAV。80 秒配乐由合成音色制作。SRT 记录文案与时间，不携带动效和引线。跨剪辑软件复用时，可把带字成片作为位置参照。

## 验证范围

本次在独立目录用发布包重建了第六版两条 80 秒视频和字幕。相同机器与依赖下，三个文件的 SHA-256 与发布原件一致。解码检查包括时间戳、黑帧、音频样本、字幕边界和片尾停留。公开版模型仅做块结构和贴图校验，未用 Blender 重新打开、完整重建或重渲整座塔。
