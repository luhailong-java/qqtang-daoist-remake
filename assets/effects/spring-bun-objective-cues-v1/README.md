# 抢包山目标提示

四种透明提示对应抢包山现有事件。画面分别采用上扬云翎、向下朱砂落尘、向内玉云和送达旗带。每幅为 256 × 256 RGBA，中心锚点 `(128, 128)`，中心 56 × 56 像素透明，便于叠放在角色、掉落目标或基地上。图集为 1024 × 256，顺序与下表一致。 [图集](bun-cues-atlas.png) · [裁切和哈希](manifest.json)

| 贴图 | 现有事件与建议摆放 |
| --- | --- |
| `bun-taken.png` | 从对方基地或地面取得包子。按事件的 `playerId` 在携带者旁显示。事件的 `team` 是包子原先所在队伍。 |
| `bun-dropped.png` | 携带者离场时掉包。按事件的 `x, y` 在掉落格上方显示，已有包子图可见。 |
| `bun-returned.png` | 拿回本队掉落的包子，规则立即恢复本队基地库存。提示以事件的 `playerId` 为位置依据。 |
| `bun-delivered.png` | 携对方包子回到本队基地。提示放在事件 `team` 对应基地附近，分数取事件的 `score`。 |

春灯道场上的 32、64 像素和 32 像素灰阶对照均保留四种不同轮廓。掉落示意使用现有 64 像素地面包子，提示放在上方。单张事件叠层已通过离线规格复验，显示和节拍待目验。 [地面叠层](scale-preview.png) · [掉落规则](../../../src/game.js#L138) · [取得、夺回和送达规则](../../../src/game.js#L160)

OpenAI 图像 API 使用槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst` 和 `max`。实际传入原创包子作云纹参考，传入春节救援效果检查玉色描边和中央留空，传入春节灯笼参考旗带的朱砂与暖金。四幅来自同一新母图，按左上、右上、左下、右下裁出。右下画稿靠近分格边缘，已核对轮廓完整，导出统一留透明边。 [包子](../../runtime/battle-props-20261112/bun.png) · [春节救援效果](../spring-festival-player-events-v1/rescued.png) · [春节灯笼](../../ui/spring-festival-v1/ornaments/lantern.png) · [原稿](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/effects/spring-bun-objective-cues-v1/prepare.py --check
```
