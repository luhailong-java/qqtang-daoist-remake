# 推箱横排地火

推箱模式的地火贴着地面从左到右展开，用低矮的朱砂焰带标出危险格。四相共用 256 × 256 RGBA 画布、中心锚点 `(128, 128)` 和可见火脚基线 `y = 168`。1024 × 256 图集从左到右排列，世界中按实际火焰格逐格摆放。 [图集](fire-row-atlas.png) · [原尺寸和哈希](manifest.json)

| 帧 | 预览区间 | 视觉状态 |
| --- | ---: | --- |
| `01-lit.png` | 0–110 毫秒 | 刚起火，赤焰带已经可辨 |
| `02-rise.png` | 110–265 毫秒 | 焰尖上扬 |
| `03-active.png` | 265–630 毫秒 | 地火维持 |
| `04-cooling.png` | 630–850 毫秒 | 焰势收低，危险格持续标识至结束 |

适用现有推箱模式的 `fire-row` 事件及 `type: 'fire'` 格。四相单次预览与现有 850 毫秒危险期对齐，逐帧节拍待目验。横排对照在春灯道场地面上显示三连危险格、间隔安全格和单独危险格，分别以 32、64、84 像素每格检查。64 像素对应当前逻辑格画布，实际显示时应按格缩放本组图。离线画稿和运行接入分属当前约定的美术和程序交付。 [单次动图](fire-row-preview.apng) · [地面缩放](row-context.png) · [火焰格规则](../../../src/game.js#L230)

实际生成输入是项目原创云焰的散焰帧与春节灯笼，分别用于参考火沿造型及朱砂暖金的材质。四帧均从同一张新母图按左上、右上、左下、右下的次序裁出。OpenAI 图像 API 使用槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst` 和 `max`。 [散焰参考](../spring-cloudfire-burst-v1/03-disperse.png) · [灯笼参考](../../ui/spring-festival-v1/ornaments/lantern.png) · [原稿](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/effects/spring-box-fire-row-v1/prepare.py --check
```
