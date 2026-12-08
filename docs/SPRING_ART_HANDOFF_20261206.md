# 《灵葫大作战》春节美术交付与验收

## 独立版

`linghu-spring-preview-20261206.zip` 包含 698 个运行文件，SHA-256 为 `eb22db80b8b4b06edc13e379c33d646788eddd743c22889912f41c1c21617748`。成包已逐文件核对，583 张 PNG 或 APNG 和 21 份音频均从实际 HTTP 入口逐字节读回，113 项自动测试全部通过。 [发行清单](../release-file-list.json)

12 月 7 日候选 `linghu-spring-preview-20261207.zip` 包含 701 个运行文件，SHA-256 为 `63c74a7d2c16bca34579a7a2a0d6e82b17c35097596c20e88afd21712dfdc48f`。586 张 PNG 或 APNG 和 21 份音频通过成包 HTTP 字节校验。大厅邀约按当前房间权限绘制「可加入」和「刚结束」，顶栏接入原创断线、恢复中和在线图。断网时首次重连未连通会保留当前本地身份。系统设置的声音开关与顶栏共用画稿，并响应键盘和焦点。桌面及触屏验证了邀请、真实战斗结束、失败后再重连和减弱动态效果。完整动画复验还覆盖了东向两拍腾空、受击、恢复和爆裂火云。 [邀约画稿](../assets/ui/spring-room-invitation-flags-v1/README.md) · [网络状态画稿](../assets/ui/spring-network-states-v1/README.md) · [真实浏览器路线核验](../qa/festival-route-check.mjs)

- 关羽、林冲、孙悟空和赵云各有朱绢暖金与靛绢银边两张原创试穿图，连同原有服饰覆盖 12 种可选组合，浏览器刷新后保留选择。 [逐图路径和界面用途](../assets/ui/spring-wardrobe-portraits-v1/README.md)
- 普通竞技、比武、推箱、抢包山、足球和合作探险均走查实际对局。桌面和触屏覆盖登录、建房、准备、对局及胜负结算。合作探险进入第三波并绘制首领三帧登场。林冲推射根据服务器确认的方向绘制现有四向推箱画稿，箱子被挡和实际位移均已实测。 [角色对局画稿](../assets/characters/classics-battle-motion-timelines-v1/README.md) · [推箱画稿](../assets/characters/classics-lin-chong-box-push-v1/README.md)
- 桌面与触屏用独立版引擎生成的通关快照驱动浏览器，复验四张盘龙铜灯兽退场帧都先于胜利结算窗绘出。快速结束的实战测试已进入第三波，通关画面复验使用固定快照。 [盘龙铜灯兽退场](../assets/creatures/spring-festival-boss-defeat-v1/README.md)
- 四位可选角色现均有四向抱包、推箱和推射、足球踢泡及铜针自救。共 80 张动作图，其中 60 张为本批补绘。桌面和触屏从引擎事件快照验证了四角色 × 四玩法的 16 个案例，包含铜针的两相及抱包的合成叠层使用路径。

| 角色 | 逐图参考与实际用途 |
| --- | --- |
| 关羽 | [抱包](../assets/characters/classics-guan-yu-carry-bun-v1/README.md) · [推箱](../assets/characters/classics-guan-yu-box-push-v1/README.md) · [踢泡](../assets/characters/classics-guan-yu-soccer-kick-v1/README.md) · [铜针](../assets/characters/classics-guan-yu-needle-escape-v1/README.md) |
| 林冲 | [抱包](../assets/characters/classics-lin-chong-carry-bun-v1/README.md) · [推箱](../assets/characters/classics-lin-chong-box-push-v1/README.md) · [踢泡](../assets/characters/classics-lin-chong-soccer-kick-v1/README.md) · [铜针](../assets/characters/classics-lin-chong-needle-escape-v1/README.md) |
| 孙悟空 | [抱包](../assets/characters/classics-sun-wukong-carry-bun-v1/README.md) · [推箱](../assets/characters/classics-sun-wukong-box-push-v1/README.md) · [踢泡](../assets/characters/classics-sun-wukong-soccer-kick-v1/README.md) · [铜针](../assets/characters/classics-sun-wukong-needle-escape-v1/README.md) |
| 赵云 | [抱包](../assets/characters/classics-zhao-yun-carry-bun-v1/README.md) · [推箱](../assets/characters/classics-zhao-yun-box-push-v1/README.md) · [踢泡](../assets/characters/classics-zhao-yun-soccer-kick-v1/README.md) · [铜针](../assets/characters/classics-zhao-yun-needle-escape-v1/README.md) |

## 原生客户端

在指定客户端 `QQTang-Local/runtime/client-patched` 对 102 份清单做联合静态读回，确认 5,526 个图形资源、8,750 个非空帧位，其中 1,657 个包内资源和 3,869 个松散资源。377 张留存地图中 609 个有放置记录且能解码的站立资源已全部替换，覆盖 163,296 个放置位。85 个有放置记录且具有正生命期的爆毁资源全部替换。376 条选图目录记录使用的 325 个唯一预览路径均已换用原创画面并读回。统计对应最后一批地图破坏安装的快照，原生实机画面待验收。 [地图覆盖读回](../assets/maps/spring-native-final-carts-break-v1/map-coverage-receipt.json)

五组锻造翼饰装配后，联合静态读回包含 129 份清单、5,649 个图形资源和 10,225 个非空帧位。固定客户端直接点名且随归档提供的 27 份效果配方中，共有 29 个实名图形路径，全部与指定客户端实际装配的原创资源一致。另有四个被点名的配方缺少对应的同版文件，仍待核实。帽饰、衣饰、翼饰和泡泡共 180 份实际登记锻造配方的 35 个图形文件也全部读回。 [联合安装读回](../assets/native-client-effects/spring-native-forge-gold-feather-wing-aura-v1/installation-receipt.json) · [直接引用逐轨核对](native-direct-effect-delivery-20261206.json) · [锻造逐配方核对](native-forge-effect-delivery-20261206.json)

八种变身站走装配后，联合静态读回覆盖 146 份清单、5,715 个图形资源及 11,204 个非空帧位。原生站姿 29 个帧位，原生走姿 130 个帧位。其中玉甲蟹沿用单向两步，各立三足；其余七种各沿用四向的原生索引。 [联合数目及最新装配读回](../assets/native-client-characters/player-pilot-v1/native-transformation-panda-walk-v1/installation-receipt.json)

| 本次交付 | 逐图路径、用途与验收 |
| --- | --- |
| 张飞待机与机关触发，31 帧位 | [张飞动作](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-idle-trigger-v1/README.md) |
| 张飞原生灰阶分支，待机、触发及胜负 47 帧 | [张飞灰阶动作](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-monochrome-v1/README.md) |
| 张飞四向彩色站走分层 140 帧及六份灰阶站走 84 帧 | [衣甲和腿层](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-native-robes-v1/README.md) · [绒帽、黑髯和头脸](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-native-head-layers-v1/README.md) · [站走灰阶](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-native-basic-monochrome-v1/README.md) |
| 林冲八个四向彩色站走分层 224 帧、六份灰阶站走 84 帧 | [彩色层与选角绑定](../assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1/README.md) · [站走灰阶](../assets/native-client-characters/player-pilot-v1/classics-lin-private-gray-locomotion-v1/README.md) |
| 赵云原生五个站走图层，20 张站姿、120 张行走帧 | [银盔、发脸、衣甲和裤靴站姿](../assets/native-client-characters/player-pilot-v1/classics-zhao-yun-native-default-stand-v1/DELIVERY.md) · [四向步相](../assets/native-client-characters/player-pilot-v1/classics-zhao-yun-native-default-walk-v1/DELIVERY.md) |
| 关羽、猪八戒、鲁智深和林冲的灰阶衣装 231 帧 | [逐帧路径与角色覆盖](../assets/native-client-characters/player-pilot-v1/classics-monochrome-variants-v1/README.md) |
| 关羽四向站立和行走，冠巾与脸谱 56 帧位，衣袍与腿层 56 帧位 | [关羽冠脸](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-head-motion-v1/README.md) · [衣袍与腿层](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-robe-motion-v1/README.md) |
| 攻击、毒息、火、冰与雷五个预警，12 种战斗道具提示，15 种探险消耗品提示 | [战斗预警](../assets/native-client-effects/spring-native-combat-warnings-v1/README.md) · [对局道具](../assets/native-client-effects/spring-native-consumable-cues-v1/DELIVERY.md) · [探险消耗品](../assets/native-client-effects/spring-native-adventure-consumable-cues-v1/DELIVERY.md) |
| 降雷与散弧 14 帧、气拳和死镰 88 帧、四向引路云灯 16 帧 | [降雷和散弧](../assets/native-client-effects/spring-native-ground-lightning-v1/DELIVERY.md) · [气拳与死镰](../assets/native-client-effects/spring-native-qi-and-scythe-v1/README.md) · [四向引路云灯](../assets/native-client-effects/spring-native-four-way-guide-v1/README.md) |
| 火、冰、雷图腾 44 帧，无敌闪光和漂浮心意 24 帧，传送和共用尾光 49 帧 | [三色图腾](../assets/native-client-effects/spring-native-elemental-totem-casts-v1/README.md) · [无敌闪光](../assets/native-client-effects/spring-native-invincibility-flash-v1/DELIVERY.md) · [漂浮心意](../assets/native-client-effects/spring-native-floating-hearts-v1/DELIVERY.md) · [云焰光环](../assets/native-client-effects/spring-native-portal-transition-v1/README.md) · [传送光柱](../assets/native-client-effects/spring-native-travel-light-v1/README.md) · [共用尾光](../assets/native-client-effects/spring-native-travel-spark-v1/DELIVERY.md) |
| 泡泡锻造和帽饰锻造 113 帧，沿用六色组合 | [泡泡主效果](../assets/native-client-effects/spring-native-forge-bubble-bursts-v1/README.md) · [泡泡共用副轨](../assets/native-client-effects/spring-native-forge-bubble-secondary-v1/README.md) · [帽饰光层](../assets/native-client-effects/spring-native-forge-cap-auras-v1/README.md) |
| 衣饰光效 72 帧和五种翼饰 240 帧，均保留原生六色及左右使用规则 | [衣饰光层](../assets/native-client-effects/spring-native-forge-body-auras-v1/DELIVERY.md) · [素翎鹤翼](../assets/native-client-effects/spring-native-forge-crane-wing-aura-v1/README.md) · [丹羽火翼](../assets/native-client-effects/spring-native-forge-phoenix-wing-aura-v1/README.md) · [碧玉蝉翼](../assets/native-client-effects/spring-native-forge-cicada-wing-aura-v1/README.md) · [第四种翎羽](../assets/native-client-effects/spring-native-forge-wing4-plumes-v1/DELIVERY.md) · [第五种金羽](../assets/native-client-effects/spring-native-forge-gold-feather-wing-aura-v1/README.md) |
| 17 件高频场景物件，矿洞驿牌与地毯边，城镇朱门神龛 | [高频地图物件](../assets/maps/spring-native-frequent-props-v1/README.md) · [矿洞物件](../assets/maps/spring-native-mine-objects-v1/README.md) · [朱门神龛](../assets/maps/spring-native-preview-dependency-props-v1/README.md) |
| 田野破坏与触发，机械破坏，赛场石座、矿石和冰棘牌破坏 | [田野](../assets/maps/spring-native-field-breaks-v1/README.md) · [机械](../assets/maps/spring-native-machine-breaks-v1/README.md) · [高频破坏](../assets/maps/spring-native-popular-breaks-v1/README.md) |
| 水墙、寻宝石台和左右玉雕共 18 帧破坏，抢包山云碑与三件雕塑共 13 帧破坏 | [水墙与玉雕](../assets/maps/spring-native-wave-and-jade-breaks-v1/README.md) · [云碑和雕塑](../assets/maps/spring-native-cloud-sculpture-breaks-v1/README.md) |
| 矿洞 11 件连续墙体，公共浮雕与探险摆设 17 帧破坏 | [墙体与逐接缝验收](../assets/maps/spring-native-mine-joined-walls-v1/README.md) · [浮雕与探险破坏](../assets/maps/spring-native-relief-exploration-breaks-v1/DELIVERY.md) |
| 坦克物件、城镇和探险石台共 18 张可见破坏帧，并保留 3 个原生空位 | [逐帧用途及原生格式](../assets/maps/spring-native-tank-and-ornament-breaks-v1/DELIVERY.md) · [安装读回](../assets/maps/spring-native-tank-and-ornament-breaks-v1/installation-receipt.json) |
| 水域与练习图共 22 帧破坏，覆盖 29 张图 | [水域和练习破坏](../assets/maps/spring-native-water-break-continuation-v1/README.md) · [安装读回](../assets/maps/spring-native-water-break-continuation-v1/installation-receipt.json) |
| 收齐其余 23 个爆毁资源及推箱红封机关触发 | [轨道浮雕与石台](../assets/maps/spring-native-rail-relief-stone-breaks-v1/DELIVERY.md) · [坦克](../assets/maps/spring-native-final-tank-breaks-v1/README.md) · [练习物件](../assets/maps/spring-native-practice-ornament-breaks-v1/README.md) · [轨车与节候道具](../assets/maps/spring-native-rail-and-season-breaks-v1/README.md) · [朱焰箱](../assets/maps/spring-native-final-box-breaks-v1/README.md) · [霜晶箱](../assets/maps/spring-native-ice-box-break-v1/README.md) · [末三件推箱与红封机关](../assets/maps/spring-native-final-carts-break-v1/README.md) |
| 水玉符、探险叠叶和两件石龛共 21 帧机关触发，覆盖 637 个放置点 | [四条水系与遮蔽物序列](../assets/maps/spring-native-active-trigger-finish-v1/README.md) |
| 八件场景遮蔽物和两件探险遮蔽物的 45 帧触发。三张教程回放地图的 29 个站立资源和 7 个爆毁资源均按放置逐项读回 | [八件场景遮蔽物](../assets/maps/spring-native-hide-props-v1/README.md) · [两件探险遮蔽物](../assets/maps/spring-native-exploration-hide-continuation-v1/README.md) · [教程地图取证](../assets/maps/spring-native-exploration-hide-continuation-v1/tutorial-standing-readback.json) |
| 50 个探险关卡共用的 12 张原创章节图，6 张矿洞图、随机地图卡、水面 01 和最后三张注册选图 | [探险选图](../assets/native-client-ui/spring-native-pve-map-previews-v1/README.md) · [矿洞选图](../assets/native-client-ui/spring-native-mine-room-previews-v1/README.md) · [随机入口](../assets/native-client-ui/spring-native-random-room-preview-v1/README.md) · [水面 01](../assets/native-client-ui/spring-native-water01-room-preview-v1/README.md) · [黄金甲内外城和水面 17](../assets/native-client-ui/spring-native-last-room-previews-v1/README.md) |
| 八种变身的 29 个原生站姿 | [青羽云鸭、玉甲蟹和青岩钺童](../assets/native-client-characters/player-pilot-v1/native-transformation-standing-v1/README.md) · [墨角灵狸、如意芝灵和玉掌竹熊](../assets/native-client-characters/player-pilot-v1/native-transformation-standing-second-v1/README.md) · [轻云灯灵和金葫胖仙](../assets/characters/spring-native-temporary-form-45-46-standing-v1/README.md) |
| 八种变身的 130 个原生走姿帧位 | [青羽云鸭](../assets/characters/spring-native-cloud-duck-walk-v1/README.md) · [墨角灵狸](../assets/native-client-characters/player-pilot-v1/native-transformation-walking-42-43-v1/42/DELIVERY.md) · [如意芝灵](../assets/native-client-characters/player-pilot-v1/native-transformation-walking-42-43-v1/43/DELIVERY.md) · [玉掌竹熊](../assets/native-client-characters/player-pilot-v1/native-transformation-panda-walk-v1/README.md) · [轻云灯灵](../assets/characters/spring-native-temporary-form-45-46-walking-v1/45/DELIVERY.md) · [金葫胖仙](../assets/characters/spring-native-temporary-form-45-46-walking-v1/46/DELIVERY.md) · [玉甲蟹](../assets/native-client-characters/player-pilot-v1/native-transformation-crab-walk-v1/README.md) · [青岩钺童](../assets/native-client-characters/player-pilot-v1/native-transformation-jade-axe-walk-v1/README.md) |
| 六款随行背饰与 15 个已能确认用途的原生私用字位 | [随行背饰及逐帧回执](../assets/native-client-world/spring-native-travel-backpack-motion-v1/README.md) · [字位与安装回执](../assets/native-client-ui/spring-gbk12-legacy-extensions-v1/README.md) |
| 首批六款原生围绕物的站走，共 12 条路径、288 个帧位 | [灵糖护罩](../assets/native-client-world/spring-native-spirit-candy-ward-v1/README.md) · [爆竹流光罩](../assets/native-client-effects/spring-native-firecracker-surround-aura-v1/README.md) · [桃羽灵环](../assets/native-client-world/spring-native-peach-feather-aura-v1/README.md) · [云碟仙驾](../assets/native-client-world/spring-native-cloud-saucer-v1/README.md) · [金龙护身](../assets/native-client-effects/spring-native-golden-loong-surround-v1/README.md) · [玉风飞车](../assets/native-client-world/spring-native-jade-wind-roadster-v1/README.md) |

同版关卡取证确认 1603 中六处赤陶罐妖原用外观 69，1606 中一处云角玉犀原用外观 85。赤陶罐妖通过仅改 1603 六处外观字段的专属 86 资源接入，保留其他关卡和原共享衣层。云角玉犀沿用已有 85 绑定。两只的原生站立、行走和退场资源均已静态读回。 [赤陶罐妖装配](../assets/creatures/spring-native-jar-map-binding-v1/README.md) · [云角玉犀装配](../assets/creatures/spring-native-cloudhorn-rhino-role85-v1/README.md)

探险表中 49 关共有 467 条放置、97 个实体和 67 个外观编号，原生目录有 146 个可确定配方的动作文件。其余怪物动作、共享资源换装、真实触发和缺文件时的回退，继续按逐关登记验收。 [关卡及动作审计](../assets/creatures/spring-native-adventure-npc-placement-audit-v1/README.md)

加入簧耳钟童、铜轮小傀、绢偶小甲和簧尾机关鼠后，160 份清单的联合静态读回覆盖 5,758 个图形资源和 11,964 个非空帧位。簧耳钟童、铜轮小傀和簧尾机关鼠的独占外观合计覆盖 26 个放置。绢偶小甲是 1601 的双层角色，此批装配九条原生资源，绢囊展开资源的实际调用仍待对局确认。 [簧耳钟童](../assets/creatures/spring-native-bell-child-role103-v1/README.md) · [铜轮小傀](../assets/creatures/spring-native-copper-wheel-golem-role101-v1/README.md) · [绢偶小甲](../assets/creatures/spring-native-silk-doll-role28-v1/DELIVERY.md) · [簧尾机关鼠](../assets/creatures/spring-native-clockwork-mouse-role107-v1/README.md) · [联合装配读回](../assets/creatures/spring-native-clockwork-mouse-role107-v1/installation-receipt.json)

玉印方灵、玉轴机偶、榆钱蝶童与竹篓团怪新增 13 条原生路径及 180 个非空帧位。164 份清单的联合静态读回覆盖 5,771 个图形资源及 12,144 个非空帧位。探险表 146 条确定存在的动作路径中，28 条已换用本项目图稿，另有三条赤陶罐妖关卡专属路径。467 个放置中有 47 个的现存动作路径均已换装。三条出生资源也已装配，其原生触发仍待对局确认。 [玉印方灵](../assets/creatures/spring-native-jade-seal-role30-v1/README.md) · [玉轴机偶](../assets/creatures/spring-native-jade-axis-automaton-role105-v1/README.md) · [榆钱蝶童](../assets/creatures/spring-native-elm-wing-role84-v1/README.md) · [竹篓团怪](../assets/creatures/spring-native-bamboo-basket-role29-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-bamboo-basket-role29-v1/installation-receipt.json)

露玉水团、铜炉龟君和玉简匣君新增九条原生路径及 132 个非空帧位。167 份清单联合静态读回覆盖 5,780 个图形资源及 12,276 个非空帧位。探险确定的动作路径中已有 36 条完成换装。另有四条出生资源及赤陶罐妖的三条关卡专属动作路径。按关卡放置计算已有 50 个的现存动作路径全部换装。 [露玉水团](../assets/creatures/spring-native-dew-jade-slime-role33-v1/DELIVERY.md) · [铜炉龟君](../assets/creatures/spring-native-copper-furnace-tortoise-role102-v1/README.md) · [玉简匣君](../assets/creatures/spring-native-jade-book-chest-role73-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-jade-book-chest-role73-v1/installation-receipt.json)

灵芝盘翁与轮心机君完成站走。苔玉石灵与砂尾灵狸原先共用外观，现按怪物编号和原外观号替换 10 张探险配置的 26 个字段。两组装配后，170 份清单联合静态读回覆盖 5,792 个图形资源、12,510 个非空帧位。探险有 40 条原动作路径以及 11 条关卡专属路径完成换装，467 个放置中有 78 个的现存动作均已换装。 [灵芝盘翁](../assets/creatures/spring-native-lingzhi-elder-role68-v1/DELIVERY.md) · [轮心机君](../assets/creatures/spring-native-wheel-heart-automaton-role106-v1/README.md) · [苔玉石灵和砂尾灵狸](../assets/creatures/spring-native-moss-civet-role128-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-moss-civet-role128-v1/installation-receipt.json)

1604 的青瓷盏灵与 1605 的青铜铃精换用了各自的站立、行走和退场。六条关卡专属动作共 76 个非空帧位，保留两个原有退场空位。171 份清单联合静态读回覆盖 5,798 个图形资源和 12,586 个非空帧位，97 个探险放置的现存动作全部换装。 [逐图交付](../assets/creatures/spring-native-teacup-bronze-bell-role71-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-teacup-bronze-bell-role71-v1/installation-receipt.json)

抱籽莲童和云囊灯妖已在六张关卡接入各自的静立与四向走姿，共 60 个非空帧位。与苔玉石灵、砂尾灵狸共用的关卡保留两批的绑定。172 份清单联合静态读回覆盖 5,802 个图形资源和 12,646 个非空帧位，467 个探险放置中有 118 个的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-lotus-lantern-role126-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-lotus-lantern-role126-v1/installation-receipt.json)

簧钟蛙侯、流砂葫芦妖、铃冠蘑灵、折叶符灵和青节竹偶新增 12 条站走资源及 216 个非空帧位。175 份清单联合静态读回覆盖 5,814 个图形资源和 12,862 个非空帧位，160 个探险放置的已知动作全部换装。 [簧钟蛙侯](../assets/creatures/spring-native-bell-crown-frog-role104-v1/README.md) · [流砂葫芦妖与铃冠蘑灵](../assets/creatures/spring-native-gourd-mushroom-role129-v1/DELIVERY.md) · [折叶符灵和青节竹偶](../assets/creatures/spring-native-paper-bamboo-role127-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-paper-bamboo-role127-v1/installation-receipt.json)

木鸢机帅增加两条站走资源。碧羽绒蛾和墨苔蟾童各使用专属站走外观，保留原站立与南向走姿的帧位关系。177 份清单联合静态读回覆盖 5,820 个图形资源和 12,970 个非空帧位，176 个探险放置的已知动作全部换装。 [木鸢机帅](../assets/creatures/spring-native-jade-kite-commander-role108-v1/README.md) · [碧羽绒蛾与墨苔蟾童](../assets/creatures/spring-native-moth-and-toad-shared-role75-111-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-moth-and-toad-shared-role75-111-v1/installation-receipt.json)

潮钳小将和逐浪鳍灵在三张海湾关卡接入各自的待机与四向步态。潮钳小将保留专门修绘的背向换脚帧。178 份清单联合静态读回覆盖 5,824 个图形资源和 13,030 个非空帧位，192 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-crab-fish-role144-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-crab-fish-role144-v1/installation-receipt.json)

昼羽雪雀、岚羽巡雀、螺壳藤精与云篆卷灵完成各自的站立和四向行走。八条新增动作包含 120 个非空帧位，保留云篆卷灵在 1630 的首领位。180 份清单的联合静态读回覆盖 5,832 个图形资源和 13,150 个非空帧位，224 个探险放置的已知动作全部换装。 [昼羽雪雀和岚羽巡雀](../assets/creatures/spring-native-adventure-pair-role142-v1/DELIVERY.md) · [螺壳藤精和云篆卷灵](../assets/creatures/spring-native-vine-snail-scroll-role130-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-vine-snail-scroll-role130-v1/installation-receipt.json)

杏灯果怪、苇穗草童和玄鳞蜷蛇完成三套站立、行走及退场，共 108 个非空帧位，覆盖 25 个放置。1603 的苇穗草童与赤陶罐妖装配已合并复验。181 份清单的联合静态读回覆盖 5,841 个图形资源和 13,258 个非空帧位，249 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-apricot-reed-serpent-role70-110-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-apricot-reed-serpent-role70-110-v1/installation-receipt.json)

岚耳砂狐、踏霜岩羊和雪鬃小熊完成各自的待机与四向步态，覆盖七张关卡的 16 个放置。保留站立 100×100、行走 104×104 的原生画窗。182 份清单联合静态读回覆盖 5,847 个图形资源和 13,348 个非空帧位，265 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-adventure-trio-role138-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-trio-role138-v1/installation-receipt.json)

珊角星童、潮囊海獭和石笠山貘在三张海湾关卡换用各自的待机与四向步态，覆盖 12 个放置，保留原生镜像与重复关系。183 份清单联合静态读回覆盖 5,853 个图形资源和 13,438 个非空帧位，277 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-adventure-trio-role139-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-trio-role139-v1/installation-receipt.json)

礁帽螺卫、逐风鳐童、苔掌鼹童与霜壳穿山完成各自待机及四向行走，新增八条资源和 120 个非空帧位，覆盖 21 个放置。185 份清单联合静态读回覆盖 5,861 个图形资源和 13,558 个非空帧位，298 个探险放置的已知动作全部换装。 [礁帽螺卫和逐风鳐童](../assets/creatures/spring-native-adventure-pair-role140-v1/DELIVERY.md) · [苔掌鼹童与霜壳穿山](../assets/creatures/spring-native-adventure-pair-role143-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-pair-role143-v1/installation-receipt.json)

霜耳山兔、潮珠胆灵、松籽栗灵、卷枝藤童、初芽团精、纸甲团兵、墨鳞团蜥、青梧蛾后和玄甲团龟新增 28 条动作资源、380 个非空帧位。初芽在 1602 保留两种原画窗，纸甲团兵与苇穗草童、赤陶罐妖在 1603 同时使用专属外观。189 份清单联合静态读回覆盖 5,889 个图形资源和 13,938 个非空帧位，360 个探险放置的已知动作全部换装。 [山兔与胆灵](../assets/creatures/spring-native-adventure-pair-role141-v1/DELIVERY.md) · [松籽栗灵与卷枝藤童](../assets/creatures/spring-native-adventure-pair-role82-v1/DELIVERY.md) · [初芽、纸甲和墨鳞](../assets/creatures/spring-native-sprout-paper-lizard-role83-109-v1/DELIVERY.md) · [蛾后与团龟](../assets/creatures/spring-native-adventure-pair-role74-113-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-pair-role74-113-v1/installation-receipt.json)

玉芽藤皇、竹笙气偶、棉灵、角蚁及折叶符灵和青节竹偶的三个外观变体新增 18 条动作资源、292 个非空帧位，覆盖 22 个探险放置。四张变体关卡保留 133、134 两种源画窗的脚点和步序。192 份清单联合静态读回覆盖 5,907 个图形资源、14,230 个非空帧位，382 个探险放置的已知动作全部换装。 [玉芽藤皇与竹笙气偶](../assets/creatures/spring-native-adventure-pair-role72-v1/DELIVERY.md) · [棉灵与角蚁](../assets/creatures/spring-native-cotton-ant-role69-112-v1/DELIVERY.md) · [折叶竹偶变体](../assets/creatures/spring-native-paper-bamboo-variants-role133-134-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-paper-bamboo-variants-role133-134-v1/installation-receipt.json)

碧芝香主、锦鳞蜥童和煤玉小猊在四张图接入各自的待机、四向步态和九拍上浮退场，保留 1609 的首领标记。193 份清单联合静态读回覆盖 5,916 个图形资源、14,347 个非空帧位，388 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-adventure-trio-role79-114-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-trio-role79-114-v1/installation-receipt.json)

翠笋短卫、香囊绣怪和银杏扇灵换装站立、行走、惊觉和三条共用退场路径，共 18 条原生资源、255 个非空帧位。瓦背团猊与墨角玄獬完成各自的六拍待机和 24 拍四向行走，1603 早期装配仍能读回，1610 的瓦背团猊与银杏扇灵同时使用专属外观。195 份清单联合静态读回覆盖 5,938 个图形资源、14,662 个非空帧位，407 个探险放置的已知动作全部换装。 [翠笋、香囊与银杏](../assets/creatures/spring-native-adventure-trio-role26-v1/DELIVERY.md) · [瓦背团猊与墨角玄獬](../assets/creatures/spring-native-adventure-pair-role78-117-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-pair-role78-117-v1/installation-receipt.json)

玄灯蛛母与潜玉砚魁改用各自的六拍待机、四向行走和 11 拍收束退场。玉翅蜂童、墨鳞蟠童和砂壶驼王接入各自的九拍上浮退场与站走，1622 保留两处首领标记。两批新增 15 条动作、199 个非空帧位。另将瓦背团猊与墨角玄獬的侧面源画配准到原生东、北、西、南顺序。197 份清单联合静态读回覆盖 5,953 个图形资源和 14,861 个非空帧位，412 个探险放置的已知动作全部换装。 [玄灯蛛母与潜玉砚魁](../assets/creatures/spring-native-adventure-pair-role119-v1/DELIVERY.md) · [玉翅蜂童、墨鳞蟠童及砂壶驼王](../assets/creatures/spring-native-adventure-trio-role67-118-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-trio-role67-118-v1/installation-receipt.json)

1648 的药篓獾童两处放置换用六拍待机和四向行走，保留原有画窗、偏移及同帧复用。198 份清单联合静态读回覆盖 5,955 个图形资源、14,891 个非空帧位，414 个探险放置的已知动作全部换装。 [逐图交付](../assets/creatures/spring-native-adventure-badger-role137-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-badger-role137-v1/installation-receipt.json)

玉苔蛙童在 1609 的四处放置接入站立、行走、惊觉和三条共用退场路径，共 84 个非空帧位。瓢甲圆丁和松果小傀在 1608、1611 接入各自的待机、四向步态和九拍退场，共 78 个非空帧位。200 份清单联合静态读回覆盖 5,967 个图形资源、15,053 个非空帧位，420 个探险放置的已知动作全部换装。枫甲螳童、青瓦檐灵和墨角蝠童的现有画稿及待补动作已逐图记录。 [玉苔蛙童及待补动作](../assets/creatures/spring-native-adventure-trio-role27-v1/DELIVERY.md) · [瓢甲、松果和墨角蝠童](../assets/creatures/spring-native-adventure-trio-role77-116-v1/DELIVERY.md) · [联合装配读回](../assets/creatures/spring-native-adventure-trio-role77-116-v1/installation-receipt.json)

镇石生命值 1、2 时读取的两张散装状态图，已接入与原图逐字节对应的原创碎裂和开裂画稿。关羽胜利的三张原创姿势完成原生装配，保留原画窗、偏移及 7 像素腾起高度。202 份清单的联合静态读回覆盖 5,970 个图形资源和 15,058 个非空帧位。 [镇石两阶段证据](../assets/native-client-effects/spring-native-stone-life-states-v1/README.md) · [关羽胜利动作](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-victory-v1/README.md) · [联合装配读回](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-victory-v1/installation-receipt.json)

孙悟空和赵云各将三张已有原创胜利画稿接入原生胜利动作，共两条路径、八个非空帧位。孙悟空保留原生复帧次序，赵云保留第三帧 4 像素腾起高度。隔离副本通过试装、重装、解包读回和逐字节恢复。203 份清单的联合静态读回覆盖 5,972 个图形资源和 15,066 个非空帧位。 [逐帧原画与用途](../assets/native-client-characters/player-pilot-v1/classics-native-victories-v1/README.md) · [联合装配读回](../assets/native-client-characters/player-pilot-v1/classics-native-victories-v1/installation-receipt.json)

孙悟空、赵云和关羽补齐六条原生退场和落败路径，共 24 帧位。青云微步、竹影熊猫印、金蹄踏云和风火灵轮补齐四套四向脚印，共 84 帧位。1606 两个死镰技能的普通四向移动已确认读取四条现用效果配方，引用的三套原创图形通过读回。 [孙悟空与赵云](../assets/native-client-characters/player-pilot-v1/classics-native-defeats-v1/README.md) · [关羽退场与落败](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-defeats-v1/README.md) · [三款脚印](../assets/native-client-world/spring-native-starter-footprints-v1/README.md) · [风火灵轮](../assets/native-client-world/spring-native-windfire-footprint-v1/README.md) · [1606 特效路由](../assets/native-client-effects/spring-native-scythe-move-route-v1/README.md)

墨角蝠童、枫甲螳童和青瓦檐灵补齐 15 条动作路径及 207 个非空帧位，覆盖 1608、1610、1618、1619 的 14 处放置。209 份清单的联合静态读回覆盖 5,997 个图形资源和 15,381 个非空帧位。固定 49 张探险关卡的 467 个放置中，434 个已换完有源可核的动作路径。 [墨角蝠童](../assets/creatures/spring-native-adventure-trio-role77-116-v1/DELIVERY.md) · [枫甲螳童和青瓦檐灵](../assets/creatures/spring-native-adventure-trio-role27-v1/DELIVERY.md) · [联合装配读回](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-defeats-v1/installation-receipt.json)

貂蝉和小乔新增胜利、退场和结算落败的原创原生动作，共 6 条路径、23 个非空帧位。210 份清单的联合静态读回覆盖 6,003 个图形资源及 15,404 个非空帧位。 [逐帧交付](../assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-results-v1/README.md) · [装配读回](../assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-results-v1/installation-receipt.json)

原生更新器的升级窗口已装入 486 × 305 原创底图。已确认窗口绘制确切读取位图 130，只替换现有位图的像素区。隔离副本恢复至固定原版哈希，指定客户端也通过重装和读回。 [原生路由、安装和恢复](../assets/native-client-ui/spring-updater-native-attachment-v1/README.md)

冰石状态 2 的地霜已在指定客户端接入 `effect/Stone_Ice.eff`。新写的原生配方沿用项目原创冰花序列，贴地展开并散去。实际对局触发和清除时机待实机验证。 [原生路由、预览和读回](../assets/native-client-effects/spring-native-ice-stone-ground-frost-v1/README.md)

暖日心辉、清月心辉补齐四向站立与行走，共四条原生路径及 96 个非空帧位。以关羽和赵云的实际图层顺序核对 96 组叠放。211 份图像清单合计读回 6,007 个图形资源、15,500 个非空帧位。 [头饰预览与装配回执](../assets/native-client-world/spring-native-sun-moon-head-hearts-v1/README.md)

补齐雾石、激斗光环和竞技光环的原生配方。冰石、雾石及两种光环的四个直接引用均已装配并读回，实际关卡触发、画面层级和清除时机待实机验收。清霄环另补齐四向站立和行走两条路径的 48 个帧位。212 份图像清单合计读回 6,009 个图形资源、15,548 个非空帧位。 [雾石配方](../assets/native-client-effects/spring-native-fog-stone-ground-mist-v1/README.md) · [两份光环配方](../assets/native-client-effects/spring-native-halo-floor-cues-v1/README.md) · [清霄环预览与装配](../assets/native-client-world/spring-native-clear-sky-halo-v1/README.md)

原生探险的 49 张地图、467 处登记放置均已在指定客户端完成可查动作路径的逐关绑定与像素读回。保留地图原有坐标和首领标记。原生关卡触发、遮挡和节拍待实机验收。 [探险动作、装配与完整度证据](SPRING_NATIVE_EXPEDITION_ART_20261207.md)

刘备与孙二娘新增胜利、对局退场和结算落败六条路径，共 18 个非空帧位。云绢羽护补齐四方向的站立和行走两条路径，共 48 个帧位。218 份清单累计静态读回 6,068 个图形资源、16,247 个非空帧位。 [刘备和孙二娘结算](../assets/native-client-characters/player-pilot-v1/classics-liu-sun-native-results-v1/README.md) · [云绢羽护帧窗与装配](../assets/native-client-world/spring-native-cloud-silk-wings-v1/README.md)

关羽、貂蝉、孙悟空、赵云和小乔新增 15 条灰阶胜利、退场和落败路径，共 58 帧。关羽和赵云的兵器已修正为连贯剪影。219 份图像清单合计读回 6,083 个图形资源及 16,305 个非空帧位。商城另补上 VNET 登录使用的普通与选中两态标签，使启动界面审计确认的原创图增至 4,211 张。原生灰阶触发及 VNET 登录显示待实机验收。 [灰阶动作与修正回执](../assets/native-client-characters/player-pilot-v1/classics-result-monochrome-continuation-v1/README.md) · [商城两态原图及装配](../assets/native-client-ui/spring-native-shop-vnet-tab-v1/README.md)

心意五二零和桃心留迹新增四条已注册脚印路径及 96 个帧位。两款保留各自的原生透明度阶梯、足印窗和方向复用。220 份图像清单合计读回 6,087 个图形资源及 16,401 个非空帧位。商城标签补装后的八条界面条件路径已逐项取证，验证码临时位图单列为运行时生成内容。 [原生脚印动画与读回](../assets/native-client-world/spring-native-heart-pair-footprints-v1/README.md) · [界面条件路径和生成文件](../assets/native-client-ui/spring-native-ui-conditional-literals-v1/README.md)

孙悟空和赵云补齐等待及机关反应的彩色和灰阶衣层，共 8 条路径和 142 个非空帧位。唐僧、武松、孙尚香、刘备、孙二娘和诸葛亮另补齐 17 条已查明的灰阶结算路径和 82 个非空帧位。222 份清单累计于指定客户端静态读回 6,112 个图形资源和 16,625 个非空帧位。 [等待和机关反应](../assets/native-client-characters/player-pilot-v1/classics-sun-zhao-native-wait-v1/README.md) · [六位角色的灰阶结算](../assets/native-client-characters/player-pilot-v1/classics-result-monochrome-second-wave-v1/README.md)

荷露玉伞与绯绢喜伞补齐四向站走，按实际衣身顺序检查了 96 组叠放。心意字印与玉骨小印补齐四向淡出。两组共 8 条路径、192 个非空帧位，使 224 份清单累计读回 6,120 个图形资源及 16,817 个非空帧位。另补齐商城和库存动态读取的丹星纪念球图标，启动界面范围的 4,211 张与动态库存的这一张分别通过读回。 [伞饰叠放与挂点](../assets/native-client-world/spring-native-parasol-head-motion-v1/README.md) · [脚印四向淡出](../assets/native-client-world/spring-native-letter-skull-footprints-v1/README.md) · [库存图标](../assets/native-client-ui/spring-native-inventory-basketball-v1/README.md)

貂蝉与小乔补齐等待和机关反应的彩色与灰阶衣层，共 8 条路径、130 个非空帧位。青翎巡衣和月巡银缀披补齐站走并以三位角色核对实际叠放。珍爱左右半心翼补齐四向站走并保留各自原生复帧。两组换装共 8 条路径、192 个非空帧位。228 份清单累计静态读回 6,136 个图形资源和 17,139 个非空帧位。 [貂蝉与小乔彩色](../assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-wait-trigger-v1/README.md) · [灰阶](../assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-wait-trigger-gray-v1/README.md) · [披风叠放](../assets/native-client-world/spring-native-knight-moon-capes-v1/README.md) · [左右半心翼](../assets/native-client-world/spring-native-half-heart-mouth-motion-v1/README.md)

朱风云带冠与晴翎晨冠补齐四向站走，共 4 条路径、96 个非空帧位。固定编译层级验证四向帽层覆盖发层，林冲、关羽和赵云的 288 组静态叠放均核对发层接触及面部可见。229 份清单累计读回 6,140 个图形资源和 17,235 个非空帧位。 [帽饰叠放、路由与读回](../assets/native-client-world/spring-native-sun-dawn-cap-motion-v1/README.md)

刘备和孙二娘补齐 8 条彩色与灰阶等待和机关反应。其余 32 条已验收的彩色原画已装进指定客户端，20 位角色登记的 100 条默认彩色动作全部读回。已批准的其余 8 套头饰补完四向站走，累计达到 35/35 套。桃锦绢冠、绛罗云檐帽、鸡羽小背翼、蔷薇和翠蔓的原生站走及挂点也已核对。婚礼烟花接入两组原画共 56 帧，合成核对心焰和花焰的实际收束时间。236 份清单累计读回 6,208 个图形资源、18,470 个非空帧位。 [彩色动作联合装配](../assets/native-client-characters/player-pilot-v1/classics-native-default-actions-release-v1/README.md) · [完整头饰](../assets/native-client-world/spring-native-head-adornments-completion-v1/installation-receipt.json) · [原生婚礼烟花](../assets/native-client-effects/spring-native-wedding-fireworks-v1/README.md)

女儿国国王、沙僧和铁扇公主补齐灰阶待机、触发、胜利和落败，共 12 条路径、139 个帧位。节庆衣装、12 款泡泡和探险奖励锦囊另外补齐 28 条路径、400 个帧位。两批通过指定客户端静态读回，累计 6,248 个图形资源、19,009 个非空帧位。 [三位角色灰阶](../assets/native-client-characters/player-pilot-v1/classics-queen-sha-seng-iron-fan-monochrome-v1/installation-receipt.json) · [衣装、泡泡与锦囊](../assets/native-client-world/spring-native-featured-wardrobe-bubbles-release-v1/README.md)

脚印的 74 套目录物品与 132 条世界路径均已读回。商城的 295 款泡泡已全部装配，其中两款保留原生非标准封套。目录批次增补背饰、翼饰、口饰、帽饰、衣装与玉灵车。另补齐关羽、唐僧、武松、孙尚香、宋江、扈三娘与诸葛亮的 19 条局部染色层，至此固定包中 95 条可查的默认染色路径均使用原创素材。245 份清单累计读回 6,982 个图形资源及 30,273 个非空帧位。 [目录批次](../assets/native-client-world/spring-native-reviewed-catalog-motion-release-v1/README.md) · [19 条染色层](../assets/native-client-characters/player-pilot-v1/classics-default-cloth-monochrome-final-v1/README.md)

原生渲染器同一帧先画彩色衣层，再叠加局部染色层。依据该渲染顺序修复了较早 76 条染色路径，保留面部、手持道具与彩色主稿。这批覆盖 664 个非空帧，与后补的 19 条合计读回 95 条、925 个染色帧位。新增 8 套装备进场及首 4 套幻影。248 份清单累计读回 6,994 个图形资源及 30,357 个非空帧位。 [局部染色对照](../assets/native-client-characters/player-pilot-v1/classics-cloth-dye-layer-refinement-v1/README.md) · [进场四向对照](../assets/native-client-world/spring-native-featured-entrance-motion-v1/README.md) · [幻影预览](../assets/native-client-world/spring-native-first-afterimages-v1/README.md)

关羽和赵云的站走补上 12 条局部染色层。孙悟空和小乔补齐四向站走的 20 条专属彩色图层、300 个帧位，各自沿用登记的共用头、身和脚层。20 位默认角色的 40 条彩色主衣身站走路径已有 16 条装入原创画稿。 [关羽和赵云的染色层](../assets/native-client-characters/player-pilot-v1/classics-guan-zhao-locomotion-dye-v1/README.md) · [孙悟空站走](../assets/native-client-characters/player-pilot-v1/classics-wukong-native-locomotion-v1/README.md) · [小乔站走](../assets/native-client-characters/player-pilot-v1/classics-xiao-qiao-native-locomotion-v1/README.md)

第三批商城装配覆盖 642 条原生路径、12,177 个非空帧位。145 套口饰与 103 套幻影已完成，幻影的 106 条原生图像均已读回。进场 69/71，背饰 93/197，翼饰 41/146，环绕 17/62，衣饰 131/365，帽饰 271/447。此批联合静态读回为 8,200 个图形资源、55,278 个非空帧位。 [第三批安装与读回](../assets/native-client-world/spring-native-third-catalog-motion-release-v1/README.md) · [最后一组口饰](../assets/native-client-world/spring-native-catalog-mouth-final-candidates-v1/installation-receipt.json) · [三条幻影行走](../assets/native-client-world/spring-native-catalog-afterimages-walk-v1/installation-receipt.json) · [新增衣装](../assets/native-client-world/spring-native-catalog-additional-garments-motion-v1/installation-receipt.json) · [48 条进场](../assets/native-client-world/spring-native-catalog-entrances-completion-v1/installation-receipt.json)

孙悟空、小乔的站走又补齐 14 条局部染色层和 196 个帧位。貂蝉四向站走接入 10 条彩色图层、140 个帧位，默认主衣身累计 18/40 条。追加的商城进场已覆盖 71/71，保留贺彩队和绿衫舞童各自的原生节拍和复帧。新增三组衣装与挂点后，衣饰 183/365、背饰 97/197、翼饰 48/146。此批联合读回 8,352 个图形资源、58,630 个非空帧位。 [孙悟空与小乔染色](../assets/characters/classics-xiao-wukong-locomotion-dye-v1/README.md) · [貂蝉四向站走](../assets/native-client-characters/player-pilot-v1/classics-diao-chan-native-locomotion-v1/README.md) · [最后两条进场](../assets/native-client-world/spring-native-catalog-entrances-final-cels-v1/README.md)

16 款帽饰补齐转身时的后片和侧向佩戴，另有 8 件背饰完成四向站立和行走。两类新增 48 条原生路径、1,152 个非空帧位。帽饰累计 287/447，背饰 105/197。此批联合读回 8,400 个图形资源、59,782 个非空帧位。 [帽饰后片](../assets/native-client-world/spring-native-festival-caps-rear-angles-v1/README.md) · [飞行帽与米雪绒鼠帽](../assets/native-client-world/spring-native-festival-caps-direction-refinement-v1/README.md) · [小型背饰与披风](../assets/native-client-world/spring-native-catalog-backpack-specials-v1/README.md)

两件帽饰、三只宠物与五套福车和云座另补 20 条原生站走路径、480 个非空帧位。帽饰累计 289/447、环绕 22/62，联合读回 8,420 个图形资源及 60,262 个非空帧位。 [帽饰与挂点](../assets/native-client-world/spring-native-caps-side-margin-v1/README.md) · [宠物跑动](../assets/native-client-world/spring-native-catalog-pets-articulated-v1/README.md) · [福车与云座](../assets/native-client-world/spring-native-surroundings-cart-cloud-v1/README.md)

## 仍待完成的原生美术

角色主衣身尚有 22 条站走路径需要原创画稿。商城覆盖仍需补齐剩余的衣饰、帽饰、背饰、翼饰和环绕。实机验收包括探险怪物触发与退场、角色换装叠放、对局动画节拍和 UI 的实际显示。 [原生界面覆盖](../assets/native-client-ui/spring-native-ui-launch-census-v1/README.md) · [更新器原画](../assets/native-client-ui/spring-updater-banner-v1/README.md) · [直接特效取证](native-direct-effect-delivery-20261206.json)
