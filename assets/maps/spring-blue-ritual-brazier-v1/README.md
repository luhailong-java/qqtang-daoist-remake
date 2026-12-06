# 蓝焰法器三相

蓝焰法器是野外、矿洞和镇街共用的原创地图图元。三张分别呈现贴近角座的低焰、左扬的中焰和右卷的高焰。铜面、双角、朱漆杆和右侧坠饰使用同一张底层画稿，放在声明画布中的同一位置。

| 候选帧位 | 导出 RGBA | 帧偏移原值 | 离线画面 |
| --- | --- | --- | --- |
| 0 | 168 × 240 | (1, 14) | [低焰](01-low.png) |
| 1 | 160 × 240 | (4, 15) | [中焰](02-mid.png) |
| 2 | 164 × 236 | (2, 14) | [高焰](03-high.png) |

候选图元 17024 的占地为 1 × 1，图元偏移原值 `(0, 19)` 和上表帧偏移分别记录。图集在每列内保留声明画布 44 × 80 的 4 倍规格，逐帧导出按各自偏移重切。现有制作索引列有 `field15_8.map`、`mine15_8.map` 和 `town15_8.map` 三处引用。 [截取依据](source-layout.json) · [原生帧位元数据](../../../references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1587-elem24_stand.metadata.json) · [图集与坐标](manifest.json)

在镇街和矿洞石地分别检查了 40、64 像素格。380／260／300 毫秒是离线循环节拍。正式帧义、播放时序、运行原点和新画面待验。 [地面预览](terrain-preview.png) · [循环动图](ambient-preview.apng)

本次实传原蓝焰法器以固定造型，并传入项目春节灯笼以匹配哑光铜金和朱漆。母图左上为铜面部件，其余分别为低、中、高三个独立蓝焰画稿。使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。 [原蓝焰法器](../common/pieces/17024-blue-ritual-skull.png) · [春节灯笼](../../ui/spring-festival-v1/ornaments/lantern.png) · [母图](master-v1.png) · [完整提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/maps/spring-blue-ritual-brazier-v1/prepare.py --check
```
