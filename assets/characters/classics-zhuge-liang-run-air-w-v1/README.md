# 诸葛亮西向跑步腾空

诸葛亮向屏幕左侧跑步，保留黑金纶巾、玉绿米绢袍、朱色腰带和画面左前的白羽扇。腾空 A 从 01 的远侧落脚过渡到近腿前摆，腾空 B 为 02 后的远腿前摆。

| 资源 | 规格与用途 |
| --- | --- |
| `w-air-a.png` | 256×256 RGBA，近腿前摆，远腿向后，外伸腾空 |
| `w-air-b.png` | 256×256 RGBA，远腿前摆，近腿向后，收腿腾空 |
| `run-air-atlas.png` | 512×256 RGBA，左 A、右 B，逐格可无损回切 |
| `w-run-loop.apng` | 原着地 01 → 腾空 A → 原着地 02 → 腾空 B，四相透明循环 |
| `run-cycle-preview.png` | 124、64、40 和 24 像素地轴对照 |

地面轴从左上计量为 `(128,224)`，从左下归一化为 `(0.5,0.125)`。A、B 的最低可见画面轮廓分别离地 9、10 像素。两相的握扇点分别为 `(94,158)` 与 `(94,159)`。`manifest.json` 记录实际可见靴底、握扇点及其相对地面轴偏移。APNG 的 90、70、90、70 毫秒用于审核预览，正式节拍与画面待用户目验。

`master-v1.png` 保留两格首稿，本组采用其左侧腾空 A。由于两格首稿的腿序相近，B 单独补画，实际参考及用途见 [REFERENCE_IMAGES.md](REFERENCE_IMAGES.md)。原始提示词、实际提交、宿主返回与原图哈希均随组可查。

从仓库根目录使用含 Pillow 的 Python 重放检查。清单提供实际首尾帧与 `classics-lin-chong-e-w-air-phases-v1/prepare.py` 的复验依赖。

```powershell
python -B assets/characters/classics-zhuge-liang-run-air-w-v1/prepare.py --check
```
