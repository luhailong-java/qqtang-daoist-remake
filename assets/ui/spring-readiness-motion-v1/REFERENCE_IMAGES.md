# 春节准备反馈的实际参考

母图包含四张原画。朱砂与靛青彩绢分别对应准备和取消准备，各有展放及收拢。OpenAI 图像 API 槽位 1（`sk-proj-...crkA`）以 `gpt-image-2.6-sunburst`、`max` 请求生成。三张参考均作为实际图像输入。

| 输入 | 用途 |
| --- | --- |
| [已准备牌](../spring-player-readiness-v1/ready.png) | 暖金花边、玉勾形态和留空尺度，并作为准备段的底牌 |
| [未准备牌](../spring-player-readiness-v1/not-ready.png) | 靛青配色、沙漏轮廓和留空尺度，并作为取消准备段的底牌 |
| [春节组队画稿](../../../references/image/current-20261127/team-ui-v2.png) | 深玉、米绢、朱砂和暖金的层次，以及房间小图标的手绘质感 |

| 切片 | 实际来源 |
| --- | --- |
| `ready-ack.png` · `ready-settle.png` | [母图](master-v1.png) 左上、右上格分别置于[已准备牌](../spring-player-readiness-v1/ready.png)背面 |
| `cancel-ack.png` · `cancel-settle.png` | [母图](master-v1.png) 左下、右下格分别置于[未准备牌](../spring-player-readiness-v1/not-ready.png)背面 |
| `ready-still.png` · `not-ready-still.png` | 两张原牌分别置于同一尺寸的透明画布中央 |

[提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)
