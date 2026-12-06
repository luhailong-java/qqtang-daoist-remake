# 赤焰面具三相

赤焰面具沿用项目已有的金铜面具、象牙角、朱漆长柄和右侧双坠饰。三相分别呈现低焰、左卷焰和右扬焰，面具和长柄全程使用同一底层画稿。

| 候选帧位 | 导出 RGBA | 帧偏移原值 | 离线画面 |
| --- | --- | --- | --- |
| 0 | 168 × 256 | (1, 7) | [低焰](01-low.png) |
| 1 | 164 × 256 | (2, 7) | [左卷焰](02-lean.png) |
| 2 | 164 × 240 | (2, 11) | [右扬焰](03-crest.png) |

候选图元 17027 的原始声明画布为 44 × 80，占地为 1 × 1，图元偏移原值为 `(1, 24)`。图集每格按声明画布导出 176 × 320，独立帧按原始窗口截取。三个编码帧位均独立。现有索引的地图引用列表为空。 [截取依据](source-layout.json) · [帧位元数据](../../../references/qqtang-map-data/motion-contract/metadata-batches/batch-05/entry-1590-elem27_stand.metadata.json) · [图集与坐标](manifest.json)

离线预览使用 340／240／290 毫秒节拍，并以项目镇街、矿洞石地检查 40、64 像素格。原生查找路径、触发方式、正式帧时序和实际地图加载待验。 [地面预览](terrain-preview.png) · [循环动图](ambient-preview.apng)

图像请求实传项目既有赤焰面具和春节灯笼，使用 `gpt-image-2.6-sunburst`、`max`。母图收录干净的金铜面具和三个独立焰形。 [赤焰面具](../common/pieces/17027-flame-ritual-skull.png) · [春节灯笼](../../ui/spring-festival-v1/ornaments/lantern.png) · [母图](master-v1.png) · [提示词](prompt-v1.txt) · [回执](master-v1.png.generation.json)

```sh
python -B assets/maps/spring-flame-ritual-skull-v1/prepare.py --check
```
