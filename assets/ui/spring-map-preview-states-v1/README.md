# 春节房间地图预览状态

三张 128 × 128 RGBA 图标用于房间地图预览的状态提示。三态沿用小型描金云纹牌和暖白主符号。图标与地图画布、地图名和重试按钮独立放置。

| 文件 | 对应状态 |
| --- | --- |
| `loading.png` | 正在载入地图，琥珀底加三点 |
| `ready.png` | 地图画面已绘出，翡翠底加勾 |
| `failed.png` | 地图预览未能载入，朱砂底加叹号 |

三张图的中心锚点均为 `(64,64)`，归一化为 `(0.5,0.5)`。图标适用于 16 至 32 像素显示，状态文字与重试操作由界面提供。小尺寸预览包含深玉、浅绢与灰度三种底。

在项目根目录用已安装 Pillow 的 Python 运行 `python -B assets/ui/spring-map-preview-states-v1/prepare.py --check`，可复验透明度、来源哈希、像素尺寸和导出重放。画面待用户目验。

[小尺寸预览](scale-preview.png) · [坐标与文件哈希](manifest.json) · [逐图实际参考](REFERENCE_IMAGES.md) · [生成提示词](prompt-v1.txt)
