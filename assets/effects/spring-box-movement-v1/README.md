# 朱砂礼匣位移尾迹

朱砂礼匣在推箱模式中移动时，四向赭色尘尾贴地短现。粗端接近前进方向，细端拖向起点。东、北、西、南四幅均为 256 × 256 透明 RGBA，中心锚点为 `(128, 128)`，1024 × 256 图集按东、北、西、南排列。 [图集](box-movement-atlas.png) · [裁切、方向和哈希](manifest.json)

建议覆在现有 `box-pushed` 与 `box-shot` 事件的有效移动路径上。用 `from` 与 `to` 的坐标差选方向，画在起点至终点前一格，礼匣显示在终点。推箱移动一格时使用一次，推射可沿已经过的格显示。起终点相同则无位移尾迹，伤害、停止和破坏沿用各自的事件。 [推箱事件](../../../src/game.js#L182) · [推射事件](../../../src/game.js#L203)

对照图使用现有春灯道场地面和朱砂礼匣。每个方向展示 32 像素的一格推箱和 64 像素的两格推射。当前为透明叠层画稿，显示时长与实机效果待目验。 [场景缩放对照](scale-preview.png)

作图调用 OpenAI 图像 API，使用槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst` 和 `max`。实际输入是已采用的闭合礼匣造型、礼匣残片的赭色朱漆材质，以及现有踢泡尾迹的透明叠层和轮廓参照。四张分别从同一母图的左上、右上、左下、右下裁出。 [闭合礼匣](../../ui/spring-festival-v4/court-props/gift-crate.png) · [赭色朱漆参考](../../maps/spring-festival-gift-crate-break-v1/debris.png) · [叠层参考](../spring-bubble-kick-trails-v1/kick-e.png) · [母图](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/effects/spring-box-movement-v1/prepare.py --check
```
