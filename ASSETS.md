# 第一集资产清单

本次发布 **13 个文件，合计 2,553,604,548 字节**，另附 [SHA-256 清单](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/SHA256SUMS.txt)。体积为各发布文件的传输量之和，采用十进制 MB。压缩包与模型内含复用素材，不能据此推算未压缩体积或去重后的磁盘占用。Git 仓库中的代码和说明另计。

| 文件 | MB | 用途 |
| --- | ---: | --- |
| [ep01-yingxian.mp4](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-yingxian.mp4) | 141.31 | 带字成片 · 80 秒 |
| [ep01-clean.mp4](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-clean.mp4) | 193.28 | 无字版，保留混音 |
| [ep01-edit.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-edit.zip) | 134.53 | SRT、片尾、混音与四条独立分轨 |
| [ep01-yingxian.blend](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-yingxian.blend) | 54.54 | 可编辑模型，已内嵌八项素材 |
| [ep01-base-v5.mp4](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-base-v5.mp4) | 260.68 | 第五版 70 秒无字底片 |
| [ep01-composite.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-composite.zip) | 181.44 | 合成输入，含进出塔 120 帧、航拍照片、字体和混音 |
| [ep01-materials.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-materials.zip) | 50.87 | 八项环境与纹理、仰拍照片、第五版混音 |
| [ep01-render-01.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-01.zip) | 199.80 | 第四版 RGBA 帧 0097–0205 |
| [ep01-render-02.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-02.zip) | 217.75 | 第四版 RGBA 帧 0206–0314 |
| [ep01-render-03.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-03.zip) | 337.68 | 第四版 RGBA 帧 0315–0423 |
| [ep01-render-04.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-04.zip) | 283.06 | 第四版 RGBA 帧 0424–0532 |
| [ep01-render-05.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-05.zip) | 273.89 | 第四版 RGBA 帧 0533–0641 |
| [ep01-render-06.zip](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-render-06.zip) | 224.80 | 第四版 RGBA 帧 0642–0750 |

## 怎样少下载

- 只播片看成品，下载第一行。只看模型，下载第四行。直接剪辑用无字版加后期包。
- 改字幕、转场、音乐或片尾，使用制作分支、第五版底片和合成输入，两项数据合计 442.11 MB。
- 重剪原始画面时，再加 materials 和六个 render 包。每包 109 帧，帧号连续，共 654 帧。若从空白 Blender 场景重新生成，可跳过这六包。

## 版本范围与保留策略

第一至第三版仅整理经验，未发布旧片、废弃试拍、搜索下载、崩溃日志和缓存。第四版保留建模、测量推算、环境与主体帧，第五版保留剪辑底片和生成方法，第六版为本集定稿。

774 张原始渲染帧在发布副本中去除了文字元数据，保留相同的压缩像素流。模型的控制台历史和本机路径已清理，详见[静态核验](episodes/01-yingxian/docs/model-audit.md)。

如要清理自己的制作盘，请另行保存独有的早期版本和未公开资料。不要把本次发布当作电脑工作区的完整备份。
