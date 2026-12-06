# 春节糖泡落位波纹

糖泡落位时，地面玉纹由两道短弧展开，随后沿两侧散开。用于 `bubble-placed` 事件，以 `x`、`y` 所指格子中心定位。波纹垫在糖泡后方，泡体和读秒仍清晰可见。

四帧共用 256 × 256 RGBA 画布，格心为 `(128, 128)`，波纹中心在 `(128, 200)`。图集为 1024 × 256，四帧从左至右排列。现有糖泡按每 64 像素格绘制为 74 像素，叠层预览采用 1.5 格宽的特效画布。预览以春灯道场的地面和实际糖泡画稿检验 64 与 32 像素格。

| 阶段 | 成图 | 预览时长 |
| --- | --- | ---: |
| 短弧点亮 | `01-onset.png` | 50 毫秒 |
| 玉纹展开 | `02-pulse.png` | 65 毫秒 |
| 双弧分离 | `03-release.png` | 75 毫秒 |
| 余纹淡出 | `04-tail.png` | 105 毫秒 |

单次预览共 295 毫秒。画面与正式节拍待用户目验和实机接入。 [地面叠层预览](scale-preview.png) · [单次回放](placement-preview.apng) · [图集](placement-atlas.png) · [定位与哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md)

在项目根目录使用含 Pillow 的 Python 复验透明区域、图集回切、APNG 像素和叠泡后的小尺寸辨识。

```sh
python -B assets/effects/spring-bubble-placement-pulse-v1/prepare.py --check
```
