# 战斗特效与状态提示

十二组特效沿用 9918 联合回读中的真实技能和消耗品绑定。透明画面以项目已验收的火焰、糖浆、云气、预警和状态图作为实际生成参考。原生布局、尺寸、帧偏移、RGB565、EFF 轨道键和叠放顺序保持原值。地面环和瞄准环保留空心，竖火柱与坠火按两个独立原生资源交付。

| 原生图号 | 实际传入的项目参考 | 透明母图与用途 | 原位逐帧及首尾编码前后 |
| --- | --- | --- | --- |
| 0001 | [超强火焰药水](../spring-native-consumable-cues-v1/super-flame.png) | [母图 A 第一行](atlas-a.png)，地面火焰起势、爆燃和余焰 | [13 帧](0001/native-contact.png) |
| 0005 | [超强糖浆](../spring-native-consumable-cues-v1/super-syrup.png) | [母图 A 第二行](atlas-a.png)，糖浆增益的金红星点 | [11 帧](0005/native-contact.png) |
| 0006 | [云火爆发高点](../../effects/spring-cloudfire-burst-v1/02-peak.png) | [母图 A 第三行](atlas-a.png)，恶魔和火球落地共用的竖直火柱 | [8 帧](0006/native-contact.png) |
| 0009 | [落雷结构母图](../spring-native-ground-lightning-v1/descending-bolt-master.png) | [母图 A 第四行](atlas-a.png)，竖直的坠火头部和余烬长尾 | [4 帧](0009/native-contact.png) |
| 0012 | [救援下沿云弧](../../effects/states/rescue-lower-cloud-arc/00.png) | [母图 B 第一行](atlas-b.png)，大地技能的贴地烟圈 | [17 帧](0012/native-contact.png) |
| 0018 | [破泡轻片](../../effects/spring-bubble-break-v1/03-shards.png) | [母图 B 第二行](atlas-b.png)，备救和抵抗的银白碎片旋流 | [25 帧](0018/native-contact.png) |
| 0019 | [传送环母图](../spring-native-portal-transition-v1/ring-master.png) | [母图 B 第三行](atlas-b.png)，持续减速的朱红空心环 | [1 帧](0019/native-contact.png) |
| 0022 | [战斗攻击预警](../spring-native-combat-warnings-v1/attack.png) | [母图 B 第四行](atlas-b.png)，瞄准和木偶连线共用的八刻度定位环 | [1 帧](0022/native-contact.png) |
| 0023 | [战斗攻击预警](../spring-native-combat-warnings-v1/attack.png) | [母图 C 第一行](atlas-c.png)，减速陷阱的玫红中心点 | [1 帧](0023/native-contact.png) |
| 0025 | [三星脚印原画](../../items/footprints/icons/1332-three-stars.png) | [母图 C 第二行](atlas-c.png)，眩晕期间头顶金色星群 | [12 帧](0025/native-contact.png) |
| 0026 | [局部放电母图](../spring-native-ground-lightning-v1/local-discharge-master.png) | [母图 C 第三行](atlas-c.png)，技能共用的蓝白气劲闪芒 | [6 帧](0026/native-contact.png) |
| 0027 | [浮心原生帧](../spring-native-floating-hearts-v1/frames/frame-02.png) | [母图 C 第四行](atlas-c.png)，保留五星外形的心意闪记 | [4 帧](0027/native-contact.png) |

[母图 A 实传路径与生成记录](atlas-a.generation.json) · [母图 B 实传路径与生成记录](atlas-b.generation.json) · [母图 C 实传路径与生成记录](atlas-c.generation.json)

十二条资源合计 103 帧。每帧保持原生 Alpha 8 和 32 的可见范围与像素数。隔离包预检、应用、回读、重复应用和还原通过。客户端实战播放待走查。

[安装清单](manifest.json) · [源包规格](source-contract.json) · [原技能轨道](route-contract.json) · [逐帧记录](render-evidence.json) · [隔离包回执](fixture-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-legacy-action-cues-v1/prepare.py --check --fixture
```
