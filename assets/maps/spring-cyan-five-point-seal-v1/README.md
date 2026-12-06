# 青蓝五芒印三相

图元 17029 在野外 `field15_8.map` 和抢包 `bun20_8.map` 的制作索引中有引用。三个新画面共用项目原有的青蓝五芒盘和暖金边，盘外分别画四道、三道、两道低亮如意波纹。盘面中心和不透明的原图像素在相位间保持一致。

| 候选帧位 | 导出 RGBA | 帧偏移原值 | 成图 |
| --- | --- | --- | --- |
| 0 | 208 × 208 | (-5, -6) | [宽幅四纹](00-broad.png) |
| 1 | 192 × 192 | (-3, -4) | [三纹](01-mid.png) |
| 2 | 168 × 168 | (0, -1) | [双纹](02-quiet.png) |
| 3 | 192 × 192 | (-3, -4) | [引用第 1 张](01-mid.png) |

源帧位 1 和 3 的编码内容、原尺寸、原偏移均相同。离线播放序列保留第 3 个来源帧位对第 1 张 PNG 的引用。图集按声明画布 52 × 52 的 4 倍规格排列三个独立画面。图元占地 1 × 1，图元偏移 `(5, 7)`、`GridAttr [3855]` 与表中的帧偏移分别记录。 [制作索引摘录](source-layout.json) · [帧位元数据](../../../references/qqtang-map-data/motion-contract/metadata-batches/batch-05/entry-1592-elem29_stand.metadata.json) · [图集和坐标](manifest.json)

已检查野外草地和抢包苔石路上的 40、64 像素缩放，离线回放使用 360／200／260／200 毫秒。实际播放时序、运行原点和画面待验。 [地面预览](scale-preview.png) · [循环动图](seal-preview.apng)

生成时实际传入项目自有青蓝五芒印和镇山力印。前者提供透青釉色和圆盘几何，后者提供暗金和玉石笔触。三组新画绕盘波纹分别来自母图左上、右上、左下。使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。 [原青蓝五芒印](../common/pieces/17029-cyan-five-point-seal.png) · [镇山力印](../spring-festival-mountain-strength-seal-v1/strength-seal-resting.png) · [生成回执](master-v1.png.generation.json) · [完整提示词](prompt-v1.txt)

```sh
python -B assets/maps/spring-cyan-five-point-seal-v1/prepare.py --check
```
