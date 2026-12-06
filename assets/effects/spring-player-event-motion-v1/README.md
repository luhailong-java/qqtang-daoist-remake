# 受击、获救和返场提示

为独立春节版的三个对局事件补画出现、峰值、散去三相。每相 256 × 256 RGBA，中心 `(128,128)`，三种峰值沿用当前提示图。图集为 768 × 768，按下表从上到下排列。

| 事件 | 三相时长 | 显示规格 | 画面 |
| --- | --- | --- | --- |
| `damage` | 55 / 80 / 95 毫秒 | 43 像素，向上 37 像素 | 朱砂云纹聚拢，峰值后散成四瓣 |
| `rescued` | 100 / 145 / 225 毫秒 | 95 像素，向上 15 像素 | 两道青玉弧出现并散成云尾，中央留空 |
| `respawn` | 110 / 165 / 265 毫秒 | 105 像素，垂直偏移 0 | 玉云从下方托起，两侧退成金玉碎云 |

总时长与 `src/spring-player-art.js` 的 230、470、540 毫秒一致。三组预览保留现有显示尺寸和偏移，带角色叠放对照。 [画面与尺寸对照](scale-preview.png) · [受击动图](damage-preview.apng) · [获救动图](rescued-preview.apng) · [返场动图](respawn-preview.apng) · [帧位与哈希](manifest.json)

六张新相位来自同一母图，各列上格为出现，下格为散去。OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`，实传在用的三张静态图，分别约束朱砂风结、救援双弧和底部云座。画面及正式节拍待目验。 [受击参考](../spring-festival-player-events-v1/damage.png) · [获救参考](../spring-festival-player-events-v1/rescued.png) · [返场参考](../spring-festival-player-events-v1/respawn.png) · [母图](master-v1.png) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/effects/spring-player-event-motion-v1/prepare.py --check
```
