# 巡岁桃符灯四相

为《灵葫大作战》道家 Q 版春节地图补一组单格灯光素材。灯笼采用桃木直柱、朱漆飞檐、鎏金云角、玉色灯窗和小红结。四相共用同一底座和灯身，亮度变化留在灯窗内。

| 文件 | 规格与用途 |
| --- | --- |
| `way-lamp-dormant.png` | 144×236 RGBA，暗玉灯窗内有弱金色灯芯 |
| `way-lamp-rising.png` | 144×236 RGBA，金线自灯窗下部亮起 |
| `way-lamp-glowing.png` | 144×236 RGBA，金色光铺满前窗与侧窗 |
| `way-lamp-waning.png` | 144×236 RGBA，暖橙光回落 |
| `way-lamp-atlas.png` | 288×472 RGBA，左上暗、右上渐亮、左下全亮、右下回落 |
| `way-lamp-contact.png` | 现有草地与雪径相邻地块上的 64 与 40 像素格预览 |
| `way-lamp-preview.apng` | 左草地、右雪径，四相循环预览 |
| `master-v1.png` | 1168×1346 带原生透明通道的工具原图 |

本组对应 `assets/maps/production-index.json` 中的通用图元 `17052` 缺序列记录。它在总账中是 1×1 占地、首帧 36×59 逻辑像素、标记 4 帧，出现在 7 张场景。导出画布沿用 4 倍规格。`manifest.json` 分别记录源图元偏置 `(2,28)`、首帧图像偏置 `(1,0)` 和本组导出地面锚点 `(72,220)`。本组锚点以左上为原点，左下归一化坐标为 `(0.5,0.06779661)`。现有地图位置、占地和偏置由接入时读取原数据。APNG 的 340、200、380、250 毫秒是审核用节拍，正式时间待接入时确定。

逐图参考与实际传入顺序见 [REFERENCE_IMAGES.md](REFERENCE_IMAGES.md)。同目录的 `prompt-v1.txt`、`submission-v1.json`、`result-v1.json` 和 `master-v1.png.generation.json` 保存实际提交与返回证据。`prepare.py` 复用雪地火盆的原稿切片和小图像素对比方法，依赖文件及摘要见 `manifest.json`。

在仓库根目录通过有 Pillow 的 Python 重放离线检查。

```powershell
python -B assets/maps/spring-festival-peachwood-way-lamp-v1/prepare.py --check
```

已核验透明、共同落地轴、轮廓稳定、图集回切、四相顺序及 40 像素格的相邻状态差异。静态对照已打开检查，待用户目验。
