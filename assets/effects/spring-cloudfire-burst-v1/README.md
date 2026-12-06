# 朱砂云焰四相

《灵葫大作战》春节版对局爆发格的透明动画。聚焰由小到大，接已有朱砂云焰的峰值，再松开中心、退成四枚余烬。四相共用 256 × 256 RGBA 画布，左上坐标系中心为 `(128, 128)`。图集尺寸为 1024 × 256。

| 帧 | 预览时长 | 来源 |
| --- | ---: | --- |
| `01-ignite.png` | 55 毫秒 | 新母图左上，紧凑聚焰 |
| `02-peak.png` | 75 毫秒 | 原朱砂云焰，保留逐像素一致的峰值 |
| `03-disperse.png` | 85 毫秒 | 新母图右上，开孔散焰 |
| `04-embers.png` | 120 毫秒 | 新母图左下，余烬降低透明度 |

API 实际传入两张项目图。原云焰用于对齐旋向、轮廓和金边，春节灯笼用于对齐朱砂、纸质和暖金纹样。请求使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`）及 `gpt-image-2.6-sunburst`、`max`。 [原云焰](../spring-festival-v1/burst.png) · [春节灯笼](../../ui/spring-festival-v1/ornaments/lantern.png) · [原稿](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

335 毫秒为离线预览节拍。画面与正式节拍待用户目验。 [单次动图](burst-preview.apng) · [深浅底缩放对照](scale-preview.png) · [图集](burst-atlas.png) · [坐标和哈希](manifest.json)

```sh
python -B assets/effects/spring-cloudfire-burst-v1/prepare.py --check
```
