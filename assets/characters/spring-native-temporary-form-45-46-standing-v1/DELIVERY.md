# 轻云灯灵与金葫胖仙的原生站姿

固定客户端的 `Player45.ini` 独占 `body14501`，`Player46.ini` 独占 `body14601`。两条站姿各有四个原生方向。从实际固定画面逐格确认索引顺序为右、背、左、前，正反四面使用各自的原创画面。 [原生选中路径和帧位](stand-evidence.json) · [实尺寸深浅底与脚轴](stand-native-contact.png) · [两倍像素检查](stand-pixel-review.png)

| 角色与资源 | 实际采用的原创画稿 | 逐帧读回 |
| --- | --- | --- |
| 45 轻云灯灵 · [原生 IMG](body14501_stand.img) | [既有四面母图](../motion-generated/transformations/avatar-45-cloud-lantern-spirit/idle-four-directions-v1.png) · [当次生成记录](../motion-generated/transformations/avatar-45-cloud-lantern-spirit/idle-four-directions-v1.png.generation.json) · [实际传入的身份原画](../motion-generated/transformations/avatar-45-cloud-lantern-spirit/master.png) | [右](frames/45/00-right.png) · [背](frames/45/01-back.png) · [左](frames/45/02-left.png) · [前](frames/45/03-front.png) |
| 46 金葫胖仙 · [原生 IMG](body14601_stand.img) | [既有四面母图](../motion-generated/transformations/avatar-46-golden-gourd-sage/idle-four-directions-v1.png) · [当次生成记录](../motion-generated/transformations/avatar-46-golden-gourd-sage/idle-four-directions-v1.png.generation.json) · [实际传入的身份原画](../motion-generated/transformations/avatar-46-golden-gourd-sage/master.png) | [右](frames/46/00-right.png) · [背](frames/46/01-back.png) · [左](frames/46/02-left.png) · [前](frames/46/03-front.png) |

原有母图的名义等分线偏离透明空带。轻云灯灵在 y628–645 留有 18 行连续透明带，金葫胖仙在 y643–646 留有 4 行。分别于 y636 和 y645 裁切，八个主体均为独立连通画面。轻云灯灵各方向共用逻辑地面点 `(50,86)`，金葫胖仙共用 `(50,77)`。每个角色固定一套 X、Y 投影比例，四向仅依各自的鞋底位置平移。历史生成时两张图都实际传入了道家 Q 版邮件与组队原画作为风格参照。 [邮件原画](../../../references/image/01-mail-event.png) · [组队原画](../../../references/image/team-ui-v2.png) · [逐帧裁窗、脚轴与透明统计](stand-evidence.json)

两条 DIMG 的画布、帧头、偏移和各方向帧窗均通过隔离安装读回。轻云灯灵保留瘦长灯罩和单侧尾饰，金葫胖仙保留葫芦颈叶与圆身。后者采用独立原创轮廓，A8 可见面积为固定源的约 73%–80%。本批交付两只角色的站姿。各自的行走帧尚需按 4 方向、每向 4 帧制作，变身触发和站姿叠层待实机验收。 [隔离安装与恢复回执](temp-45-46-stand-fixture-v1/fixture-receipt.json)

执行 `python -B assets/characters/spring-native-temporary-form-45-46-standing-v1/prepare.py --fixture --check` 可复验。
