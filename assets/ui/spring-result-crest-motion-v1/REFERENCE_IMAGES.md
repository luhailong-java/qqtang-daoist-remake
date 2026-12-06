# 结算徽章入场实际参考

| 导出组 | 实传图像与用途 | 新纹样在母图中的位置 |
| --- | --- | --- |
| 胜利四相 | [现有胜利徽章](../spring-festival-v2/results/victory.png) 提供暖金、朱砂及向上轮廓。也用于每帧徽章本身与最终静态复验。 | 左上 |
| 平局四相 | [现有平局徽章](../spring-festival-v2/results/draw.png) 提供双云、青玉和暖纸色。也用于每帧徽章本身与最终静态复验。 | 右上 |
| 再接再厉四相 | [现有落败徽章](../spring-festival-v2/results/defeat.png) 提供铜红、青芽和较低的轮廓。也用于每帧徽章本身与最终静态复验。 | 左下 |

三个图像均实际传入同一次 OpenAI 图像 API 请求，使用槽位 1（`sk-proj-...crkA`），模型请求为 `gpt-image-2.6-sunburst`，画质 `max`。新纹样随徽章在场内展开并淡出。每组静止帧与对应原徽章透明像素、颜色和位置一致。 [母图](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)
