# 绛芽镇石四态

为《灵葫大作战》道家 Q 版春节地图补一组单格绛芽镇石。温润白石刻云纹，三片绛紫玉叶从镇石中央卷起，桃木短符悬在朱结下。四相可辨认同一块白石、紫玉叶和朱绳。

| 文件 | 规格与用途 |
| --- | --- |
| `rootstone-intact.png` | 160×228 RGBA，石身完好，三片芽直立 |
| `rootstone-cracked.png` | 160×228 RGBA，石面开裂，符签斜落与枝叶下垂 |
| `rootstone-fallen.png` | 160×228 RGBA，裂石倒伏，大叶落到低石底座旁 |
| `rootstone-remnant.png` | 160×228 RGBA，贴地石片、紫叶碎片和朱绳 |
| `rootstone-atlas.png` | 320×456 RGBA，左上完好、右上开裂、左下倒伏、右下残片 |
| `rootstone-contact.png` | 矿洞石砖和探险石径上的 64 与 40 像素格对照 |
| `rootstone-preview.apng` | 同时显示两地面，播放一次四态变化 |

本组对应地图图元 `17048` 的四帧缺项记录，见于 `pve10_8` 与 `pve16_4`。源占地 `1×1`，首帧逻辑画布 `40×57`，图元偏置 `(0,17)`，首帧偏置 `(0,0)`，`GridAttr [0]` 和 `lifeTime 1` 都原样登记。4 倍导出地面轴以左上原点计为 `(80,211)`，对应左下归一坐标 `(0.5,0.07456140)`。切片与源偏置分别写在 `manifest.json`。四种破损外观和顺序为本批原创美术，APNG 以 540、220、320、560 毫秒演示，正式节拍待接入确认。

`master-v1.png` 保留宿主原图。逐图参考、实际请求、宿主返回、原图和依赖哈希均随组保存，见 [REFERENCE_IMAGES.md](REFERENCE_IMAGES.md) 和 [manifest.json](manifest.json)。

从项目根目录使用含 Pillow 的 Python 重放检查。

```powershell
python -B assets/maps/spring-festival-violet-rootstone-v1/prepare.py --check
```

透明、地面轴、图集回切和四相小图差异已离线检查。画面待用户目验。
