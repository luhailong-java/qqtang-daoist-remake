# 12 月 7 日原生探险美术交付

## 指定客户端的怪物动作

直接读取指定的 `QQTang-Local/runtime/client-patched`，核对固定 v1.3.4 的 49 张探险地图、467 处登记放置、104 个实装外观号，以及实装资源和原创清单的 SHA-256。42 份地图配置的差异均限于怪物 `ImageID` 字段，原来的首领标记和放置坐标一致。角色动作及各层的统计以本次读回时的 `object.idx` 为准，SHA-256 为 `1ae1cd91c617272b7b87875cbc5a7e369c817fbca9f8b9f60531aed4c7c29242`。 [固定版动作绑定和资源清单](../assets/creatures/spring-native-exploration-bindings-v1/README.md)

| 动作 | 有原创资源的放置 | 实装路径与验收情况 |
| --- | ---: | --- |
| 站立、行走 | 各 467 / 467 | 各 105 条实存路径全部匹配原创清单。指定客户端读回时，各有 466 处放置的全部登记层齐备。1601 露玉水团 `NPCID 30036`、`ImageID 33` 的 `cloth13301` 主层使用原创图。补绘的两个 `cladorn13301` 第二层补足了交付素材，已经单独完成隔离验收。 [露玉水团主层](../assets/creatures/spring-native-dew-jade-slime-role33-v1/DELIVERY.md) · [第二层原画与装配清单](../assets/creatures/spring-native-dew-jade-slime-role33-secondary-v1/README.md) |
| 触发 `trigger` | 32 / 467 | 7 条实存路径已核对，剩余 435 处没有同名动作文件。 |
| 倒地 `die` | 184 / 467 | 44 条实存路径已核对，剩余 283 处没有同名动作文件。 |
| 落败 `lose` | 32 / 467 | 7 条实存路径已核对，剩余 435 处没有同名动作文件。 |
| `cry` | 32 / 467 | 7 条同名实存路径通过读回，同一衣层的 `cry`、`die`、`lose` 字节一致。单独调用待实机确认。 |
| 出生 `birth` | 4 / 467 | 4 条同衣层文件通过读回，何时调用待实机确认。 |
| 胜利 `win`、待机 `wait` | 各 0 / 467 | 当前两种动作各有 104 条已登记普通路径缺文件，实际回退待实机确认。 |

固定包的 150 个可解码资源包括 143 条普通动作路径、3 条字节别名 `cry` 和 4 条同衣层 `birth`。逐放置比较已确认原有站、走、触发、倒地与落败对应路径均已装配本项目图稿。技能攻击、独立受击、动作回退、播放节拍和视觉效果仍待实机走查。 [固定版路径与缺件审计](../assets/creatures/spring-native-adventure-npc-placement-audit-v1/README.md)

| 指定关卡与怪物 | 固定版 ImageID | 指定客户端读回 |
| --- | ---: | --- |
| 1603 赤陶罐妖 `NPCID 30005`，6 处 | `69` | 6 处均改接私有 `86` 与衣层 `28601`。三条已装路径解码为 6 帧站立、24 帧四向行走、8 帧倒地。 [配置与安装](../assets/creatures/spring-native-jar-map-binding-v1/README.md) |
| 1606 云角玉犀 `NPCID 30014`，1 处 | `85` | 现用地图配置与固定版逐字节一致。`85/18501` 的三条已装路径解码为 6 帧站立、24 帧四向行走、6 帧倒地。`icon_85.img` 首领头像也匹配原创清单。 [角色动作](../assets/creatures/spring-native-cloudhorn-rhino-role85-v1/README.md) · [首领头像](../assets/native-client-ui/spring-cloudhorn-rhino-boss-portrait-v1/README.md) |

两份关卡配置的固定版 ImageID 已由两套读取实现交叉核对。两只的三个动作与玉犀头像共七条实装图形均按原创清单校验并解码。玉犀技能 `21029` 的四向移动死镰配方与三套原创图形也已核对。无方向后缀的配方仍缺，是否会在有效非四向目标下触发待实机确认。 [ImageID 双读证据](../assets/creatures/spring-native-cloudhorn-rhino-role85-v1/imageid-evidence.json) · [死镰移动路线](../assets/native-client-effects/spring-native-scythe-move-route-v1/README.md)

## 分批交付

| 本批新增原创覆盖的放置 | 原画、实际参考与装配证据 |
| --- | --- |
| 枫甲螳童和青瓦檐灵，10 处 | [惊觉、退场及装配](../assets/creatures/spring-native-adventure-trio-role27-v1/DELIVERY.md) |
| 墨角蝠童，4 处 | [四向走姿及装配](../assets/creatures/spring-native-adventure-trio-role77-116-v1/DELIVERY.md) |
| 黑龙王国六只怪物，11 处 | [12 张动作原画及逐帧路由](../assets/creatures/spring-native-adventure-solo-roles120-125-v1/DELIVERY.md) |
| 镇林木魁、砂鼎铜兽，6 处 | [4 张动作原画及双首领战场绑定](../assets/creatures/spring-native-adventure-pair-role131-v1/DELIVERY.md) |
| 探险后段八只怪物，16 处 | [18 张动作原画及逐关绑定](../assets/creatures/spring-native-adventure-late-roles81-136-v1/DELIVERY.md) |

同批候选也收录孙悟空和赵云的胜利动作、诸葛亮的胜利、落败和云魂退场，以及唐僧的三种结算动作。每组说明列出项目原画、实际参考、逐帧使用位置和隔离装配回执。 [孙悟空和赵云](../assets/native-client-characters/player-pilot-v1/classics-native-victories-v1/README.md) · [诸葛亮胜利](../assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-victory-v1/README.md) · [诸葛亮落败](../assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/README.md) · [诸葛亮退场](../assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-departure-v1/README.md) · [唐僧结算](../assets/native-client-characters/player-pilot-v1/classics-tang-seng-native-results-v1/README.md)

同版还装配了武松、孙尚香与宋江的胜利、退场和落败，以及玉枢电光球的头饰站走。该批指定客户端的静态读回快照包含探险在内的 6,060 个图形资源、16,181 个非空帧位。可移植候选在固定源包副本验证了安装、重复应用、解码和恢复，也核对了四份新特效配置、字体、启动画面及更新器位图。 [武松](../assets/native-client-characters/player-pilot-v1/classics-wu-song-native-results-v1/README.md) · [孙尚香](../assets/native-client-characters/player-pilot-v1/classics-sun-shangxiang-native-results-v1/README.md) · [宋江](../assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-results-v1/README.md) · [玉枢电光球](../assets/native-client-world/spring-native-jade-electric-orb-v1/README.md)

后续原生动作增加关羽的 11 帧待机和 23 帧机关触发，扈三娘的 11 位胜利、9 位云魂退场、原有 1 位终止空帧及 2 位落败。两组附逐图生成回执、实际传入参考、原生解码联系图及安装恢复记录。 [关羽待机与触发](../assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-wait-trigger-v1/README.md) · [扈三娘结算](../assets/native-client-characters/player-pilot-v1/classics-hu-sanniang-native-results-v1/README.md)

20 位默认角色的 100 条普通衣层动作通过候选包逐路径读回，包含胜利、落败、退场、待机和机关触发。头饰 35 件的已登记世界路径均已覆盖。商城精选糖泡 12 款完成四相驻留，探险奖励新增春礼锦囊四向站走。下列记录保留每个原画、生成时实际传入的项目参考及原生帧。 [第一组糖泡](../assets/native-client-world/spring-native-featured-bubbles-first-v1/README.md) · [第二组糖泡](../assets/native-client-world/spring-native-featured-bubbles-second-v1/README.md) · [头饰补齐](../assets/native-client-world/spring-native-head-adornments-completion-v1/README.md) · [探险春礼锦囊](../assets/native-client-world/spring-native-adventure-award-sack-v1/README.md)

固定商城商品配置还登记帽饰、衣装、背饰、翅膀和面部装扮。新审计按实际商城商品编号、背包装备路径及客户端读回检查每件状态。商城精选先补赤羽披衣、青玉巡衣、桃蝶华服和海纹夏衣。 [四套衣装的原画和世界预览](../assets/native-client-world/spring-native-featured-garments-first-v1/README.md) · [商城与探险装扮审计](../scripts/audit-native-wardrobe-routes.py)

商城 295 款糖泡的落地循环和 74 件足迹的 132 条原生路径已全部通过隔离安装读回。最后两种糖泡封装保留原始文件长度、帧头和附加区间，附加的完整帧和切片均已换成原创像素。藏在声明帧之外的像素在原生运行时何时被读取仍待实机确认。 [常规糖泡逐款原画](../assets/native-client-world/spring-native-catalog-bubbles-motion-v1/README.md) · [特殊糖泡逐张生图与原生帧](../assets/native-client-world/spring-native-extended-bubbles-v1/README.md) · [逐款足迹原画及用途](../assets/native-client-world/spring-native-catalog-footprints-motion-v1/ORIGINAL_ART.md)

商城有世界图形的三组精选商品，每组 12 件，都已通过原生路径读回。新衣装进一步覆盖 12 件短衫球衣和 16 件礼服战袍。背饰和翅饰本轮新增 49 件，头饰已覆盖 35 件。按固定配置确认宠物类型和模型路径，首个原创跟随模型完成原生试装。 [玄玉机甲与座车](../assets/native-client-world/spring-native-featured-ear-automaton-v1/README.md) · [短衫球衣](../assets/native-client-world/spring-native-catalog-jerseys-motion-v1/README.md) · [礼服战袍](../assets/native-client-world/spring-native-catalog-formal-garments-motion-v1/README.md) · [背饰](../assets/native-client-world/spring-native-catalog-backpacks-motion-v1/README.md) · [翅饰](../assets/native-client-world/spring-native-catalog-wing-adornments-motion-v1/README.md) · [宠物模型](../assets/native-client-world/spring-native-catalog-pets-next-v1/README.md)

## 追加的对局外观

入场动画的 71 款、幻影的 103 款、口饰的 145 件均已通过隔离装配读回。最后两套入场分别是六人贺彩队和绿衫舞童，有独立肢体动作并保留原生帧位和复帧。 [两套入场预览及逐图参考](../assets/native-client-world/spring-native-catalog-entrances-final-cels-v1/README.md) · [幻影驻留](../assets/native-client-world/spring-native-catalog-afterimages-motion-v1/README.md) · [口饰交付](../assets/native-client-world/spring-native-catalog-mouth-final-candidates-v1/README.md)

| 追加资产 | 实际原画及用途 |
| --- | --- |
| 148 套衣装 | [116 套春节袍甲](../assets/native-client-world/spring-native-catalog-band-fitted-apparel-v1/ORIGINAL_ART.md) · [28 套特殊衣装与领巾](../assets/native-client-world/spring-native-catalog-shaped-costumes-v1/ORIGINAL_ART.md) · [4 套青龙护法衣装](../assets/native-client-world/spring-native-dragon-guard-armor-motion-v1/README.md) |
| 30 款帽饰的新增视向 | [14 款独立后视](../assets/native-client-world/spring-native-festival-caps-rear-angles-v1/README.md) · [2 款帽身后片与正面](../assets/native-client-world/spring-native-festival-caps-direction-refinement-v1/README.md) · [2 款帽檐与绢环](../assets/native-client-world/spring-native-caps-side-margin-v1/README.md) · [6 款帽身叠放](../assets/native-client-world/spring-native-festival-caps-clearance-v1/README.md) · [6 款帽体与透明罩](../assets/native-client-world/spring-native-festival-caps-mount-calibration-v1/README.md) |
| 16 件背饰 | [第一组四向原画](../assets/native-client-world/spring-native-catalog-backpack-specials-v1/ORIGINAL_ART.md) · [第二组四向原画](../assets/native-client-world/spring-native-catalog-held-backpack-cels-v1/ORIGINAL_ART.md) |
| 42 件翼饰 | [首组 12 件](../assets/native-client-world/spring-native-catalog-wing-adornments-cels-v1/ORIGINAL_ART.md) · [第二组 8 件](../assets/native-client-world/spring-native-catalog-wing-adornments-panels-v1/ORIGINAL_ART.md) · [第三组 7 件](../assets/native-client-world/spring-native-catalog-wing-adornments-surfaces-v1/ORIGINAL_ART.md) · [第四组 7 件](../assets/native-client-world/spring-native-catalog-wing-adornments-lacquer-v1/ORIGINAL_ART.md) · [第五组 8 件](../assets/native-client-world/spring-native-catalog-wing-adornments-filigree-v1/ORIGINAL_ART.md) |
| 7 件坐骑与环绕 | [福猪车、云座及飞舱](../assets/native-client-world/spring-native-surroundings-cart-cloud-v1/README.md) · [金玉踏轮和福钱绕身](../assets/native-client-world/spring-native-surroundings-orbits-v1/README.md) |
| 7 种宠物站走和初始兔 | [灵鸡与颅蝠](../assets/native-client-world/spring-native-catalog-pets-articulated-v1/README.md) · [灵鹤与灵龙](../assets/native-client-world/spring-native-catalog-pets-cranes-and-loongs-v1/README.md) · [朱绳玉铃兔](../assets/native-client-world/spring-native-pet100-silk-rabbit-v1/README.md) |

初始灵伴的松散图采用朱绳玉铃兔，包内图采用奶玉小灵团。两条包内资源经过专用入口隔离装配、重复应用和恢复，松散兔始终按冻结哈希校验。客户端加载优先级与触发条件待实机确认。 [双轨绑定](../assets/native-client-world/spring-native-catalog-pet100-lane-audit-v1/README.md) · [小灵团逐图与回执](../assets/native-client-world/spring-native-pet100-cloud-seed-packed-v1/README.md)

后续各组分别保存了实际项目原画、复用位置、视觉预览与可复验清单。

| 追加类型 | 逐图来源和动作 |
| --- | --- |
| 帽饰四向 | [14 件侧向与后片](../assets/native-client-world/spring-native-festival-caps-profile-v1/README.md) · [14 件耳罩、护壳和绢带](../assets/native-client-world/spring-native-festival-caps-attachment-v1/README.md) · [15 件绢冠和绒帽](../assets/native-client-world/spring-native-festival-caps-silhouettes-v1/README.md) |
| 衣装和背饰 | [祭袍与玉兔软鞋](../assets/native-client-world/spring-native-catalog-apparel-fit-finishes-v1/README.md) · [20 件原生背饰](../assets/native-client-world/spring-native-catalog-back-ornament-profiles-v1/ORIGINAL_ART.md) |
| 翅翼与仪仗 | [8 件旗、花与坠饰](../assets/native-client-world/spring-native-catalog-fpack-props-v1/ORIGINAL_ART.md) · [3 件分层灵饰](../assets/native-client-world/spring-native-catalog-fpack-props-detached-v1/ORIGINAL_ART.md) · [9 件侧向挂件](../assets/native-client-world/spring-native-catalog-wing-adornments-extra-profiles-v1/ORIGINAL_ART.md) · [6 件仪仗](../assets/native-client-world/spring-native-catalog-fpack-ceremony-v1/ORIGINAL_ART.md) · [4 件配对](../assets/native-client-world/spring-native-catalog-wing-adornments-paired-ornaments-v1/ORIGINAL_ART.md) · [3 件长柄挂件](../assets/native-client-world/spring-native-catalog-fpack-relics-v1/ORIGINAL_ART.md) |
| 成长宠物 | [首组 6 种四级外观](../assets/native-client-world/spring-native-catalog-pets-junior-v1/README.md) · [第二组 6 种四级外观](../assets/native-client-world/spring-native-catalog-pets-junior-second-v1/README.md) · [四级彩羽灵鸡](../assets/native-client-world/spring-native-catalog-pets-chick-growth-v1/README.md) |
| 春节座驾和商城控件 | [8 件春节座驾](../assets/native-client-world/spring-native-surroundings-festival-vehicles-v1/ORIGINAL_ART.md) · [VNET 专区双态标签](../assets/native-client-ui/spring-native-shop-vnet-tab-v1/README.md) · [纪念篮球图标](../assets/native-client-ui/spring-native-inventory-basketball-v1/README.md) |

## 候选包扩展验收

可移植候选已完成 9,918 个图形资源和 93,542 个非空帧位的联合读回，并通过从固定源包安装、重复应用和还原。固定商城登记的衣装覆盖 365/365，帽饰覆盖 447/447，后背饰覆盖 180/197，翼饰与仪仗覆盖 146/146，坐骑及环绕覆盖 62/62。宠物的 248 条逻辑站走路径已全部通过原创读回，初始灵伴的两条包内资源另由专用装配流程校验。

| 新增范围 | 逐图路径、用途、预览和回执 |
| --- | --- |
| 四向衣装原画 | [礼衣与短披](../assets/native-client-world/spring-native-catalog-drawn-garment-views-v1/README.md) · [绒袄与莲瓣罗裙](../assets/native-client-world/spring-native-catalog-tailored-profile-redraws-v1/README.md) · [舞衣、披肩和杏兜](../assets/native-client-world/spring-native-catalog-festival-textile-turns-v1/README.md) · [墨玫绢身裙的附加帧](../assets/native-client-world/spring-native-black-rose-dress-v1/README.md) · [泳圈、山灵衣、围巾和冰叶甲](../assets/native-client-world/spring-native-catalog-festival-wraps-v1/README.md) |
| 四向帽型、发型和面饰 | [四款首组头部蒙皮](../assets/native-client-world/spring-native-festival-caps-skins-v1/README.md) · [四款发型](../assets/native-client-world/spring-native-festival-caps-hair-skins-v1/README.md) · [六款瑞兽面饰](../assets/native-client-world/spring-native-festival-caps-mascot-skins-v1/README.md) · [六款节庆冠盔](../assets/native-client-world/spring-native-festival-caps-forged-skins-v1/README.md) |
| 仪仗、挂件和座驾 | [成对漆筒](../assets/native-client-world/spring-native-fpack42-twin-cylinders-v1/README.md) · [朱砂云印](../assets/native-client-world/spring-native-fpack124-cinnabar-cloud-seal-v1/README.md) · [云猫金杖](../assets/native-client-world/spring-native-fpack98-cat-cloud-wand-v1/README.md) · [玉手绸带](../assets/native-client-world/spring-native-fpack99-jade-hand-ribbons-v1/README.md) · [紫焰灯羽](../assets/native-client-world/spring-native-fpack119-lantern-motes-v1/README.md) · [玉辔白马](../assets/native-client-world/spring-native-fpack129-ivory-horse-v1/README.md) · [四款春节赛车](../assets/native-client-world/spring-native-open-wheel-cars-v1/README.md) |
| 新生及成长宠物 | [玉铃奶牛](../assets/native-client-world/spring-native-pet-growth-jade-calf-v1/README.md) · [墨绢灯蝶](../assets/native-client-world/spring-native-pet-growth-ink-lantern-moth-v1/README.md) · [云脊青麟](../assets/native-client-world/spring-native-pet-growth-cloud-spine-loong-v1/README.md) · [铜潮甲蟹](../assets/native-client-world/spring-native-pet-growth-bronze-crab-v1/README.md) · [织彩灵雀](../assets/native-client-world/spring-native-pet-growth-woven-sunbird-v1/README.md) · [松灯灵树](../assets/native-client-world/spring-native-pet-growth-pine-lantern-v1/README.md) · [霜纹玉驹](../assets/native-client-world/spring-native-pet-growth-frost-colt-v1/README.md) |

另有阶段装配已经逐批冻结，包括 [四款座驾](../assets/native-client-world/spring-native-festival-rider-turns-v1/README.md)、[护身灵光](../assets/native-client-world/spring-native-festival-aura-turns-v1/README.md)、[三个灵兽头与玄玉面](../assets/native-client-world/spring-native-festival-caps-four-crests-v1/README.md)、[墨砂耳灵](../assets/native-client-world/spring-native-pet-growth-ink-ear-v1/README.md) 与 [岁囊灯使](../assets/native-client-world/spring-native-pet-growth-festival-courier-v1/README.md)。

最近的四向座驾与披风含原生独立的四帧站立和二十四帧行走。成长宠物同时核对幼体和成体，包括必须共用的尾段。 [春节座驾](../assets/native-client-world/spring-native-festival-jade-vehicles-v1/README.md) · [双兽座驾](../assets/native-client-world/spring-native-festival-mantle-rides-v1/README.md) · [两件环绕披风](../assets/native-client-world/spring-native-split-surrounding-capes-v1/README.md) · [玉潮鲲](../assets/native-client-world/spring-native-pet-growth-glazed-tide-kun-v1/README.md)

候选包依据固定源包实测安装、重复应用与恢复。覆盖统计来自路径和解码画面，原生运行时的图层、触发、回退、特效消失时机和完整对局仍待实际走查。

## 12 月 8 日商城背饰与战斗光效

本轮隔离读回覆盖 10,000 个图形、94,823 个非空帧位。固定商城背饰、翼饰、衣装、帽饰、坐骑及环绕均已全数核对。独立浏览器版以桌面和触屏完成同一场对战，双端均显示结算动画。

197 件固定商城背饰的站立和行走已通过联合回读。以下实装是这批最后追加的原画与原生帧记录。 [节庆兵器与法杖](../assets/native-client-world/spring-native-npack-ritual-polearms-and-charms-v1/README.md) · [道具与玩具](../assets/native-client-world/spring-native-npack-festival-tools-and-toys-v1/README.md) · [骨铃杖与紫霄灵剑](../assets/native-client-world/spring-native-bone-staff-and-spirit-jian-v1/README.md) · [云星杖与流光笔](../assets/native-client-world/spring-native-npack-scroll-charms-v1/README.md)

从 49 张探险地图登记的怪物技能，以及通用与探险可用消耗品的原生配方追溯，补齐了 48 条原先仍调用旧图的光效路径，共 465 个非空帧。下列逐图记录包括实际上传的项目参考、原生时窗、首尾画面及固定包的复验回执。

| 实际玩法 | 原画、装配与验收 |
| --- | --- |
| 罐妖毒雾、震地和冰阵附加烟云 | [双层原生时窗](../assets/native-client-effects/spring-native-jar-and-burst-mist-v1/README.md) |
| 直接冲击、蓄力、减速与持续状态 | [十二个探险状态效果](../assets/native-client-effects/spring-native-adventure-impact-phases-v1/README.md) |
| 常规行动、火球、夜灵、万能药与解毒 | [十个动作效果与时窗](../assets/native-client-effects/spring-native-legacy-adventure-action-cues-v1/README.md) |
| 火焰药水、减速圈、目标环、旋晕及爱心 | [十二个技能与药剂提示](../assets/native-client-effects/spring-native-legacy-action-cues-v1/README.md) |
| 体力、治疗、力量和其他可用消耗品 | [三组消耗品原生光效](../assets/native-client-effects/spring-native-adventure-consumable-field-fx-v1/README.md) |

64 份固定战斗配方的资源号、时刻及哈希已经复核。四向死镰与火弹均保有固定版的方向配方和原创图层。技能号 21092 与 21099 至 21107 共 72 处地图挂接在固定包缺少技能性质记录，实际处理待原生走查。

1606 关的 500 毫秒死镰蓄势采用同类技能作参照，使用原创玉色蓄力与气珠另行编排。1615 关的两处章鱼光圈登记共用现有同族配方的原样别名。两张原生时序的回读与新增文件的重复安装和还原均已验证。 [三处准备动作的配方与时窗](../assets/native-client-effects/spring-native-adventure-prepare-recipes-v1/README.md)
