# 春节沙地风铃石标

砂岩拱门内悬铜绿铃，暖金云纹与朱绳压在暖砂色石面上。四张状态图共用沙地单格的轮廓与落点。

| 状态 | 画面 |
| --- | --- |
| `desert-windbell-intact.png` | 石拱完好，铜铃居中垂挂 |
| `desert-windbell-cracked.png` | 拱沿缺口、支柱开裂，铜铃斜挂 |
| `desert-windbell-fallen.png` | 半截石拱落在底座上，铜铃侧倒 |
| `desert-windbell-remnant.png` | 贴地碎石、短朱绳及一片铜绿残迹 |

单帧为 256 × 256 RGBA。512 × 512 图集按左上、右上、左下、右下排列，切片坐标随清单保存。美术按 1 × 1 格制作，地面锚点为自左上计的 `(128,220)`，左下归一化坐标为 `(0.5,36/256)`。适用范围为本项目的独立美术素材。宿主决定地图位置、碰撞和状态切换。

40 与 64 像素预览以项目自有沙地贴图为底。离线检查核对原稿和参考图哈希、横竖向透明边、拱洞透明、贴地锚点、图集复拼和缩小后的相邻状态。用户目验与游戏内核验待完成。

在仓库根目录运行 `python -B assets/maps/spring-festival-desert-object-states-v1/prepare.py --check` 可按原字节复现。脚本沿用既有 [雪地道具裁切与对齐](../spring-festival-snow-braziers-v1/prepare.py) 中的处理函数。内置图像工具输出的 C 盘原稿及同字节项目副本均保留。

[小尺寸沙地预览](desert-windbell-preview.png) · [透明图集](desert-windbell-atlas.png) · [坐标、裁切与哈希](manifest.json) · [逐图实际参考](REFERENCE_IMAGES.md) · [实际提示词](prompt-v1.txt)
