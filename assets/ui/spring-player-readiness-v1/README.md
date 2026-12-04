# 春节房间席位三态

已占用的真人席位可使用这组三态牌。房主用金褐亭檐，已准备用深玉勾，未准备用靛青沙漏。三张同用暖金云纹描边与朱砂云珠，适配「百灯会」和队伍面板的春节材质。

| 文件 | 所示状态 |
| --- | --- |
| `host.png` | 房主 |
| `ready.png` | 真人已准备 |
| `not-ready.png` | 真人未准备 |

三图均为 128 × 128 RGBA，中心锚点为左上坐标 `(64,64)`，归一化为 `(0.5,0.5)`。32、24、16 像素下均已做深玉、浅绢和灰度检查。建议以 24 像素作为常用展示大小，并保留现有席位文字。

在仓库根目录执行 `python -B assets/ui/spring-player-readiness-v1/prepare.py --check` 可复验透明切片、图像与来源哈希，依赖 Python 和 Pillow。现已通过离线检查，画面待用户目验。

[小尺寸预览](scale-preview.png) · [透明切片与坐标](manifest.json) · [逐图实际参考](REFERENCE_IMAGES.md) · [生图原提示词](prompt-v1.txt)
