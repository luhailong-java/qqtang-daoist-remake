# 盘龙铜灯兽第三波登场

春灯道场合作探险进入第三波时，`spawnWave` 将首位怪物标为首领，ID 为 `wave-3-monster-1`。当前道场专用首领图件为盘龙铜灯兽站姿。本批补齐落爪、立身、昂首鸣叫和收势四相，便于在第三波事件后单次播放，再交回既有站姿。 [第三波生成逻辑](../../../src/game.js#L235) · [道场首领图件选择](../../../src/render-battle-art.js#L141)

| 图件 | 动作及预览时长 |
| --- | --- |
| [arrival-01.png](arrival-01.png) | 压身落爪，110 毫秒 |
| [arrival-02.png](arrival-02.png) | 立身抬头，110 毫秒 |
| [arrival-03.png](arrival-03.png) | 昂首张口，180 毫秒 |
| [arrival-04.png](arrival-04.png) | 闭口收势，140 毫秒 |

单帧为 384 × 384 RGBA，图集为 768 × 768，按行排列。脚底地轴沿用步行动作，从左上计量为 `(192,361)`，从左下计量的归一化轴心为 `(0.5,23/384)`。540 毫秒的单次回放用于离线审画。实际渲染、正式节拍及画面待验。

使用 Pillow 执行 `python -B assets/creatures/spring-festival-boss-arrival-v1/prepare.py --check` 可重算并核对母图与参考哈希、透明帧和 64／84 像素轮廓、图集回切、APNG 逐帧像素与时长。场上 84 像素对照使用现有春灯道场地面。 [站姿及尺寸对照](arrival-contact.png) · [单次动作回放](arrival-preview.apng) · [图集](arrival-atlas.png) · [切片与哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md)
