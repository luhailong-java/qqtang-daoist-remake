# 探险消耗品空间特效

消耗品使用后的场内光效分为治疗与力量、护体与碎光、药液与星闪三批，共有 12 条原生图形、134 帧。原有技能和消耗品配方保留资源号、绘制顺序、关键时刻、染色和挂点。身体周围的光环留出可辨角色的中心，治疗十字、护盾、泡状冲击和伤害亮芒使用不同轮廓。

| 原生图形 | 场内用途 | 原画与逐帧预览 | 实际传入的项目图 |
| --- | --- | --- | --- |
| `object/magic/magic0002.img` | 力量之源及共用火系蓄力的朱金焰环 | [母图](0002/master.png) · [帧表](0002/native-contact.png) | [爆焰峰值](../../effects/spring-cloudfire-burst-v1/02-peak.png) · [共用焰环](../spring-native-portal-transition-v1/ring-master.png) |
| `object/magic/magic0088.img` | 体力药水与共用穿墙效果的细珠光 | [母图](0088/master.png) · [帧表](0088/native-contact.png) | [返场亮峰](../../effects/spring-player-event-motion-v1/respawn-02-peak.png) · [救援散开](../../effects/spring-player-event-motion-v1/rescued-03-release.png) |
| `object/magic/magic0103.img` | 医疗包和急救包的复苏朱红十字 | [母图](0103/master.png) · [帧表](0103/native-contact.png) | [医疗包](../../items/icons/20050-medical-kit.png) · [返场亮峰](../../effects/spring-player-event-motion-v1/respawn-02-peak.png) |
| `object/magic/magic0126.img` | 小、中、大体力药水共用的金芯珠光 | [母图](0126/master.png) · [帧表](0126/native-contact.png) | [返场亮峰](../../effects/spring-player-event-motion-v1/respawn-02-peak.png) · [落泡光点](../../effects/spring-sky-bubble-landing-v1/01-cue.png) |
| `object/magic/magic0082.img` | 玫瑰药水的绯金花瓣旋流 | [母图](0082/master.png) · [帧表](0082/native-contact.png) | [玫瑰药水](../../items/icons/20040-rose-potion.png) · [救援亮峰](../../effects/spring-player-event-motion-v1/rescued-02-peak.png) |
| `object/magic/magic0087.img` | 过期牛奶及共用蓄力的青白碎光 | [母图](0087/master.png) · [帧表](0087/native-contact.png) | [碎盾星点](../../effects/spring-jade-shield-break-v1/03-scatter.png) · [救援亮峰](../../effects/spring-player-event-motion-v1/rescued-02-peak.png) |
| `object/magic/magic0105.img` | 无敌药剂的玉盾闪光 | [母图](0105/master.png) · [帧表](0105/native-contact.png) | [青玉护盾](../../runtime/battle-props-20261112/shield.png) · [护盾扣合](../../effects/spring-jade-shield-activation-v1/03-latch.png) |
| `object/magic/magic0106.img` | 嘲笑与抗性药剂的水玉同心波 | [母图](0106/master.png) · [帧表](0106/native-contact.png) | [气泡透明外壳](../../effects/states/protection-bubble/03.png) · [护盾合拢](../../effects/spring-jade-shield-activation-v1/02-close.png) |
| `object/magic/magic0122.img` | 过期牛奶的霜蓝药雾 | [母图](0122/master.png) · [帧表](0122/native-contact.png) | [东向风带](../../effects/spring-bubble-kick-trails-v1/kick-e.png) · [救援亮峰](../../effects/spring-player-event-motion-v1/rescued-02-peak.png) |
| `object/magic/magic0123.img` | 无限糖浆的蜂金旋流和滴珠 | [母图](0123/master.png) · [帧表](0123/native-contact.png) | [无限糖浆](../../items/icons/20048-endless-syrup.png) · [共用焰环](../spring-native-portal-transition-v1/ring-master.png) |
| `object/magic/magic0124.img` | 酷比的力量触发的淡紫回转细电 | [母图](0124/master.png) · [帧表](0124/native-contact.png) | [酷比的力量](../../items/icons/20038-recovery-glove.png) · [局部电光母图](../spring-native-ground-lightning-v1/local-discharge-master.png) |
| `object/magic/magic0125.img` | 超强泻药的粉紫药闪与花晶 | [母图](0125/master.png) · [帧表](0125/native-contact.png) | [药罐图标](../../items/icons/20027-comic-herb-jar.png) · [碎盾星点](../../effects/spring-jade-shield-break-v1/03-scatter.png) |

每个资源目录保存实际调用参数、参考图摘要、未改动的生图原件及逐帧原生回读。半尺寸帧表交替使用深浅底色。各目录的 `native-motion.png` 采用该资源一条原配方的帧间隔展示序列，全部消费轨的关键帧和参数记录在安装证据中。

- 治疗与力量共 42 帧。 [清单](healing-and-strength/manifest.json) · [逐帧与配方](healing-and-strength/render-evidence.json) · [隔离回执](healing-and-strength/fixture-receipt.json)
- 护体与碎光共 38 帧。 [清单](glints-and-wards/manifest.json) · [逐帧与配方](glints-and-wards/render-evidence.json) · [隔离回执](glints-and-wards/fixture-receipt.json)
- 药液与星闪共 54 帧。 [清单](elixir-fields/manifest.json) · [逐帧与配方](elixir-fields/render-evidence.json) · [隔离回执](elixir-fields/fixture-receipt.json)

离线装配检查覆盖尺寸、帧偏移、非像素字节、透明度直方图、可见外窗、安装、重复安装和恢复。水玉波和蜂金旋流在原可见外窗内随画稿调整了内层高光范围，两档透明度的像素数量保持一致。原生游戏中的混色及多轨叠加需在游戏内验收。
