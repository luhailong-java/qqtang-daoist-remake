# 春节结算徽章入场

胜利是朱砂与暖金的向上云饰，平局是两侧均衡展开的玉绢云纹，再接再厉是靠下的铜红花瓣。云饰与原徽章合成四相。终帧逐像素回到原徽章。减少动态效果时直接用现有静态原图。

| 现有结果值 | 回放 | 静态徽章 |
| --- | --- | --- |
| `victory` | [胜利](victory-preview.apng) | [金灯冠](../spring-festival-v2/results/victory.png) |
| `draw` | [平局](draw-preview.apng) | [玉绢双云](../spring-festival-v2/results/draw.png) |
| `defeat` | [再接再厉](defeat-preview.apng) | [暖炉青芽](../spring-festival-v2/results/defeat.png) |

每个结果含出现、展开、收势和静止四张 512 × 512 RGBA，预览依次停留 55、65、75、140 毫秒，共 335 毫秒。图集为 2048 × 1536，上至下依次为胜、平、负。结果类型沿用现有结果数据。接入时，结果文字、比分和按钮与徽章同时就绪，徽章动效只播一次。 [144 与 112 像素预览](scale-preview.png) · [图集](crest-motion-atlas.png) · [切片坐标及哈希](manifest.json) · [实际参考](REFERENCE_IMAGES.md)

资源通过透明、图集回切、原徽章逐像素对照和动图复验。画面与正式节拍待用户审看和实机接入。

```sh
python -B assets/ui/spring-result-crest-motion-v1/prepare.py --check
```
