# 孙悟空正面胜负过渡

猴王胜利时把空手从面颊旁收向胸口，落败时垂眼、松肩并把空手移向腿前。原有金箍棒、金冠、红巾、虎纹围裳及短尾随动作保留。两张中间姿态采用同一地面基点。

| 资源 | 规格与用途 |
| --- | --- |
| `victory-mid.png`、`defeat-mid.png` | 256 × 256 RGBA，每张的像素空间原点在左上，脚底锚点为 `(128,224)`。 |
| `result-transitions-atlas.png` | 512 × 256 RGBA，左格胜利，右格落败；每格 256 × 256。 |
| `victory-preview.apng`、`defeat-preview.apng` | 每条按已有首帧、新中间帧、已有尾帧排列，离线预览时长为 190、130、320 毫秒。 |
| `master-v1.png`、`manifest.json` | 未改动的透明原稿及透明边界、脚底位置、切片和来源哈希。 |

使用 Pillow 运行 `python -B prepare.py --check`，可复验母图和四张参考、两张切片、精确拼图及三相回放。画面目验和正式节拍待确认。 [三相预览](result-transition-contact.png) · [逐图参考](REFERENCE_IMAGES.md)
