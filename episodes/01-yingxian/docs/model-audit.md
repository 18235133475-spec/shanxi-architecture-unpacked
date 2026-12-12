# 应县木塔 · Blender 公开副本静态核验

公开副本沿用第四版竖屏木构模型。第五、六版另有摄影合成、标题、音效与剪辑时间线，仅打开此模型看不到完整成片。模型放在 `第四版/03_Blender工程/`，贴图解包路径指向 `第四版/assets/`。

## 核验结果

- 文件头为 `BLENDER-v405`。Zstandard 的 104 个压缩帧已逐帧回读并复核寻址表。解压共 118,587,351 字节，67,178 个数据块的块头、顺序、长度、标识与原工程均一致。结构定义和结束标记完整。
- 含 3 个场景、3,151 个对象、382 个网格、71 个材质、3 台相机、129 个动作。已将 8 张图像和对应打包记录中的 16 处本机路径改为 Blender 相对路径，清理 2 条控制台历史与 3 个目录字段中的路径信息。其余数据块逐字节一致。
- 已沿打包图像的指针逐项读取内嵌内容，与外部文件逐字节核对。8 个文件均完整。两张实景照片在后期使用，未打包进模型。
- 核验使用二进制结构解析与文件比对，未启动 Blender 重新打开或试渲染该公开副本。

模型文件共 54,535,576 字节，SHA-256 为 `6da79f1a67d05254e869f78c97a5a0955a7c95e21ee23c19cc96c77e6037715a`。

## 内嵌纹理与环境光

以下素材来自 [Poly Haven](https://polyhaven.com/license)，按 CC0 提供。

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `concrete_floor_worn_02_diff_1k.jpg` | 708,284 | `ff489f9196bb19d908981f4e9cde48f915a9860986b6718357c04e8a088bb744` |
| `grey_plaster_02_diff_1k.jpg` | 772,312 | `c455b6513a37908480eedd59f697719649aca97d3c76525718a77d7d600e2d22` |
| `kiara_2_sunrise_4k.hdr` | 25,749,376 | `f06d8b697c97cbaf4614ff82ae65530ed85ec6ab515bdfa4edaa6901ec2c0079` |
| `plaster_grey_04_diff_1k.jpg` | 456,938 | `e78df7d6e762fe767634278e14316564e0d4510031986239458994ec9fc5410d` |
| `red_plaster_weathered_diff_2k.jpg` | 3,129,853 | `2868cf4e90ad9fde121a3696aedca294dccb916fb253fe7cfdf5c199639a7730` |
| `rough_wood_diff_2k.jpg` | 2,223,327 | `0bd2b3195db9b54d55aa0f842801220ec5e1d389f5fc1e670b378bdaca3f8e7b` |
| `rough_wood_disp_2k.jpg` | 418,227 | `f41a9053cd5404e439edc6b2f901b322e9d6e43c1d775abfc7ae70439a96f522` |
| `rough_wood_rough_2k.jpg` | 810,338 | `38343cb062e7fadcda513ded0b17271c9d7f1da56765d03508dc84c8ff1bd475` |
