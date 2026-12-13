# 拆解山西古建

> **[制作前必读](BEFORE_PRODUCTION.md)**　准备制作新一集或补拍镜头，请先看选题、Blender 渲染、关键帧展示和多 Agent 审片要求。

**第一集　应县木塔　/　六道檐，几层塔？**

从塔尖往下数，有六道屋檐。再从底层往上数，只有五排门窗。多出来的那道檐在哪儿？还有四层，又藏在了哪儿？

[下载 80 秒正片](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-yingxian.mp4) · [打开 Blender 模型](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-yingxian.blend) · [全部资产](ASSETS.md) · [六版复盘](episodes/01-yingxian/docs/retrospective.md)

| 数屋檐 | 找暗层 | 顺着斜撑看 | 看木销如何入孔 |
| :---: | :---: | :---: | :---: |
| ![六道檐](https://raw.githubusercontent.com/18235133475-spec/shanxi-architecture-unpacked/ep01-production/episodes/01-yingxian/preview/count.jpg) | ![展开后数暗层](https://raw.githubusercontent.com/18235133475-spec/shanxi-architecture-unpacked/ep01-production/episodes/01-yingxian/preview/layers.jpg) | ![暗层内的三角木构](https://raw.githubusercontent.com/18235133475-spec/shanxi-architecture-unpacked/ep01-production/episodes/01-yingxian/preview/brace.jpg) | ![斗拱里的木销](https://raw.githubusercontent.com/18235133475-spec/shanxi-architecture-unpacked/ep01-production/episodes/01-yingxian/preview/pin.jpg) |

这条片子从十五秒的拆装演示，剪到八十秒。我们把两次计数留给观众，让镜头沿着第四、第五明层之间的空隙推进去，最后落到一枚木销上。整座塔合拢时，刚才看清的东西又藏起来了。

## 想拿它做什么？

| 用途 | 从这里开始 |
| --- | --- |
| 看成片或剪自己的版本 | [无字片](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-clean.mp4) · [后期包与四条分轨](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/download/ep01-v1.0.0/ep01-edit.zip) · [发布页](https://github.com/18235133475-spec/shanxi-architecture-unpacked/releases/tag/ep01-v1.0.0) |
| 看模型、改动效或补新机位 | [制作分支](https://github.com/18235133475-spec/shanxi-architecture-unpacked/tree/ep01-production) · [下载制作代码 ZIP](https://github.com/18235133475-spec/shanxi-architecture-unpacked/archive/refs/heads/ep01-production.zip) · [复现指南](REPRODUCE.md) |
| 让 AI 接手或做下一集 | [制作前必读](BEFORE_PRODUCTION.md) · [AGENTS.md](AGENTS.md) · [项目参数](https://github.com/18235133475-spec/shanxi-architecture-unpacked/blob/ep01-production/episodes/01-yingxian/project.json) · [带校验值的资产清单](https://github.com/18235133475-spec/shanxi-architecture-unpacked/blob/ep01-production/episodes/01-yingxian/assets.json) |

**只挑自己要的材料。** 公开资产约 2.55 GB。仅用第一集已有底片重新合成时，制作代码和约 442 MB 输入即可完成。新增三维镜头必须用 Blender 制作和渲染。主分支是阅读入口，第一集的可执行文件和镜头数据在 `ep01-production` 分支。GitHub 自动生成的主分支压缩包仅含文档。

## 这次遇到的三个问题

**模型为什么看着偏瘦？** 对齐相机后，第一层正檐窄了 9 个像素，第三层檐却宽了 15 个。把整塔一起拉宽会把一处误差带到另一处。复盘记录了如何用 27 个对照点分别校正机位、轮廓和拆分距离。

**为什么进塔时会跳一下？** 两个旧镜头之间没有拍到柱间那段路。我们补渲了 120 张帧，用三组构件网格检查相机，再按照窗光的变化调整曝光。六声木鱼对应六道檐，木销落下和合拢用两种木响。

**最后一镜应该留下什么？** 风铎旁已经回答了“五明四暗，共九层”。最后只留下整塔、系列名和第一集的名字，钟声自然收住。

## 证据和使用范围

实景照片与三维演示合成，结构按论文的分段尺度和规整柱网推算。实塔每根柱子的倾斜、内部榫孔和修缮情况未逐件复原。不能用作现场测绘或结构鉴定。

本项目由作者自愿免费分享。原创脚本采用 MIT，原创图文、模型与影片按 CC BY-SA 4.0 公开。请保留照片和资料出处，见[署名与许可](CREDITS.md)。

*Shanxi Architecture Unpacked · Episode 01, Yingxian Wooden Pagoda. An open production notebook with a Blender scene, reusable footage, audio stems, camera paths and a reproducible compositing workflow.*
