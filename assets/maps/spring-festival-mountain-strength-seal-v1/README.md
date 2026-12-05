# 镇山力印三相

为《灵葫大作战》道家 Q 版春节地图补一组矿洞、镇街共用的单格力印。圆形青玉盘保留弯臂力量符号，以铜金云缘、浮雕和腕间朱绳统一成同一枚符印，光相变化发生在圆盘内。

| 成图 | 规格与用途 |
| --- | --- |
| `strength-seal-resting.png` | 160×160 RGBA，静置时的暗玉和暗金浮雕 |
| `strength-seal-gathering.png` | 160×160 RGBA，青光汇入和一圈暖金边 |
| `strength-seal-peak.png` | 160×160 RGBA，明亮暖金浮雕与内圈玉光 |
| `strength-seal-atlas.png` | 480×160 RGBA，左至右是静置、蓄光、全亮 |
| `strength-seal-contact.png` | 原地图矿石路和镇街木地上的 64 与 40 像素格对照 |
| `strength-seal-preview.apng` | 64 像素格循环，左矿石路，右镇街木地 |

本组对应总账通用图元 `17025` 的三帧缺项，源占地 `1×1`，首帧逻辑画布 `40×40`，见于 `mine14_8`、`mine15_8`、`town15_8`。导出沿用 4 倍画布，左上原点的图像中心锚 `(80,80)` 与左下原点的归一锚 `(0.5,0.5)` 均表示印盘中心。清单分别保留图元偏置 `(0,0)`、首帧偏置 `(2,7)` 和 `GridAttr [3840]` 证据。正式节拍待确认，APNG 中 360、210、300 毫秒是当前对照节拍。

`master-v1.png` 是保留的首稿，靠近顶部。以首稿和三张项目参考补画得到 `master-v2.png`，每个圆印周边有足够空白。切片使用母图每格中央的干净窗口，完整轮廓留有透明边，原稿外围的杂点仍保存在原图。两个图像调用均保留宿主原图、提示词、实际传入图、返回元数据与 SHA-256。逐图路径见 [REFERENCE_IMAGES.md](REFERENCE_IMAGES.md)，坐标与依赖见 [manifest.json](manifest.json)。

从仓库根目录使用含 Pillow 的 Python 重放核验。

```powershell
python -B assets/maps/spring-festival-mountain-strength-seal-v1/prepare.py --check
```

已离线核对透明、印盘中心、图集回切、三个视觉档位和两类 40 像素背景下的辨识度。用户目验待确认。
