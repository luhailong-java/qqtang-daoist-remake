# 《灵葫大作战》新增美术安装与上线验收

本页记录指定 QQTang-Local 客户端的资源读回。原生对局的画风、遮挡、播放速度和界面观感仍待实机验收。

| 范围 | 已验收的素材与安装 |
| --- | --- |
| 林冲默认衣装 | 四向站立和行走共 16 条原生路径、224 个分层帧位。追加六条专属头身足路径，十条专属衣装与头部路径换用原创资源。另补发冠、衣装和靴缘六条灰阶路径，共 84 帧位。 [默认站走读回](../assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1/installation-receipt.json) · [灰阶读回](../assets/native-client-characters/player-pilot-v1/classics-lin-private-gray-locomotion-v1/installation-receipt.json) |
| 六款旅行背饰 | 蹴云圆囊、月兔行囊、云栖考拉囊、山灵小熊囊、福豚锦囊和灵酪甜筒囊。站立与行走共 12 条原生路径、288 个帧位，保留原生偏移、朝向、镜像和重复关系。 [逐件清单和预览](../assets/native-client-world/spring-native-travel-backpack-motion-v1/README.md) · [实际读回](../assets/native-client-world/spring-native-travel-backpack-motion-v1/installation-receipt.json) |
| 地图 | 留存地图中 609 个有放置记录且可解码的站立资源、85 个有放置记录的爆毁资源，以及选择界面的 325 张原生缩略图均已有原创安装读回。 [站立和破坏验收](SPRING_NATIVE_ART_CONTINUATION_20261206.md) |
| 对局效果 | 固定客户端直接点名且随版提供的 27 份效果配方共使用 29 条唯一原生图形路径，逐一对应已安装原创作品。另有四个直接点名的文件在固定版中缺失。 [路径和时间轴核对](native-direct-effect-delivery-20261206.json) |
| 原生 UI | 固定版登记的 4,210 个图形路径全部匹配指定客户端的原创安装哈希。启动动画、影片、字库和启动图标也通过读回。另有九个界面文案或布局声明中的图形路径缺对应文件，现有核验记录逐项说明。 [原生 UI 核验](../assets/native-client-ui/spring-native-ui-launch-census-v1/README.md) |
| 原生字库 | 15 个有编码依据的旧字形装入 `GBK12.bmp`。保留此前字库的尺寸、字宽和其余槽位，五个尚缺语义依据的旧槽保留缺字显示。 [预览与读回](../assets/native-client-ui/spring-gbk12-legacy-extensions-v1/README.md) |
| 探险怪物动作 | 赤陶罐妖与云角玉犀各补后、左、右三个视角，每个视角七种姿势。连同已有前侧作品，每只各有 28 个原创四向姿势。 [四向缩略对照及回放](../assets/creatures/spring-exploration-monster-profile-states-v1/README.md) · [后侧源稿](../assets/creatures/spring-exploration-monster-rear-states-v1/README.md) |

林冲灰阶安装后的联合读回包含 5,698 个已登记图形资源和 10,978 个有图像数据的帧位。可回退安装在隔离目录验证。项目自动测试共通过 113 项。 [完整安装回执](../assets/native-client-characters/player-pilot-v1/classics-lin-private-gray-locomotion-v1/installation-receipt.json)

探险账记录 97 个实体，原生世界动作映射仍待逐项确认。1603 的赤陶罐妖 `30005` 和 1606 的云角玉犀 `30014` 仍需同版本的解码关卡记录核对 `ImageID`。林冲的装备挂点和衣装组合、其余角色动作、实际战斗和界面时序仍需实机确认。 [探险登记账](../assets/maps/exploration/creatures/motion-contract/entity-motion-contract.json) · [关卡和图像号证据](../assets/creatures/spring-native-npc-world-route-audit-v1/README.md)
