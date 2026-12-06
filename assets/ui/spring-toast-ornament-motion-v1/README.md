# 春节全局提示条动效

适用于现有 `toast(text)`。入场时两侧梅结展开，中段使用原提示底板，收尾只在两端留下颜色更浅的折瓣。正文继续由界面绘制，三个画面在中央正文区逐像素一致。

三张均为 768 × 122 RGBA，沿用原底板的 26／67／26／67 九宫格边界，预览以 140／2880／180 毫秒播放，合计 3200 毫秒。减少动态效果时可直接使用中段静态底板。 [160 与 320 像素预览](scale-preview.png) · [单次动图](notice-preview.apng) · [图集](notice-atlas.png) · [九宫格、正文安全区和哈希](manifest.json)

OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。原提示底板用于匹配梅结和位置，计时牌用于匹配暖金与深玉。母图上排为两侧入场花结，下排为两侧收尾折瓣。画面及正式节拍待目验。 [原提示底板](../spring-festival-settings-v1/toast/plate.png) · [计时牌](../spring-festival-v3/scoreboard/timer.png) · [母图](master-v1.png) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/ui/spring-toast-ornament-motion-v1/prepare.py --check
```
