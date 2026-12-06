# 《灵葫大作战》原生美术交付与验收记录

指定客户端为下载目录中的 `QQTang-Local/runtime/client-patched`。本页记录实际安装和逐帧读回。原生运行观感和目标设备实测按项目约定由用户验收。

| 对局内容 | 交付与读回 |
| --- | --- |
| 三个教程回放 | 29 个站立图元和 7 个破坏资源均逐条绑定。房间的三张对应地图缩略图、原生教程的四张缩略图已换为原创画面。 [教程地图核对](SPRING_TUTORIAL_NATIVE_ART_WAVE_20261206.md) · [房间缩略图](../assets/native-client-ui/spring-replay-map-previews-v1/README.md) |
| 正式地图 | 已安装目录内全部 45 个多帧站立图元，包含 377 张留存地图实际使用的 32 个。其余 13 个图元在留存地图中没有放置记录。新装的不同地图资源保留目标图元层、帧窗、偏移和既有重复关系。 [正式地图预览](../assets/maps/spring-native-production-motion-v1/native-contact.png) · [炼炉和蓝焰](../assets/maps/spring-native-production-cauldrons-v1/native-contact.png) · [宝藏火盆](../assets/maps/spring-native-treasure-brazier-v2/native-contact.png) |
| 地表与场景触发 | 12 种无缝重复地表、8 种带方向标记的地表和两处猪栏的 24 帧触发动画均已安装。猪栏覆盖 17 张留存地图，保留前栏和底座。另有 7 个城镇、冰雪与矿洞摆件完成接入，涉及 71 张地图。三种雪偶各新增两帧原生眼部闪色，城镇和矿洞道具补齐四条破坏状态。 [雪偶触发](../assets/maps/spring-native-snow-figure-trigger-v1/native-contact.png) · [场景破坏](../assets/maps/spring-native-production-prop-break-v1/README.md) · [新增摆件](../assets/maps/spring-native-production-static-props-v1/native-contact.png) · [地表](../assets/maps/spring-native-production-ground-v1/repeat-preview.png) · [机关地表](../assets/maps/spring-native-mechanism-floors-v1/native-contact.png) · [猪栏](../assets/maps/spring-native-pig-trigger-v1/native-contact.png) |
| 原生对局道具 | 对局道具目录中的全部 18 条待机路径覆盖 128 个非空原生帧位。新绘的青玉扳手、云纹匕首也保留了逐帧窗口、浮动和重复顺序。 [基础道具](../assets/native-client-world/spring-native-equipment-wave-v1/native-contact.png) · [青玉扳手与云纹匕首](../assets/native-client-world/spring-native-equipment-wave-v4/README.md) |
| 林冲 | 六条独立的默认单层动作覆盖 60 个原生帧位。四向站姿另有经过原生像素窗口和接缝校验的合成预览。 [胜利](../assets/native-client-characters/player-pilot-v1/classics-lin-victory-v1/native-review.png) · [失利](../assets/native-client-characters/player-pilot-v1/classics-lin-defeat-v1/README.md) · [待机](../assets/native-client-characters/player-pilot-v1/classics-lin-idle-v1/native-review.png) · [触发](../assets/native-client-characters/player-pilot-v1/classics-lin-trigger-v1/README.md) · [四向站姿](../assets/native-client-characters/player-pilot-v1/classics-lin-composite-v4/stand-native-review.png) |
| 张飞 | 默认胜利、失利、哭泣和落败动作共 16 帧位，已逐帧读回。 [胜利动作](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-victory-v1/README.md) · [失利、哭泣与落败](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-defeat-v1/README.md) |
| 对局开场与房间 | 「准备」、「开战」和共用扫光覆盖原生开场动画使用的三个资源。定位箭头与金光覆盖两轨 12 个帧位。房间模式标识覆盖 35 条原生路径。 [开场字牌与扫光](../assets/native-client-effects/spring-native-battle-countdown-v1/native-contact.png) · [玩家定位](../assets/native-client-effects/spring-native-player-locator-v1/native-contact.png) · [模式标识](../assets/native-client-ui/spring-native-map-mode-select-v1/README.md) |

本轮分批新增 90 条原生图形路径、370 个非空帧位。联合静态读回 4,861 个图像资源和 7,560 个非空帧位。留存地图中有放置记录且原始图形可解码的 609 个图元编号中，已有 398 个换用原创站立资源。原生安装以固定包逐项复核，隔离夹具检查了安装、重复安装和精确恢复。 本次运行的 113 项 Node 测试全部通过。 [联合安装回执](native-spring-production-art-installation-20261206.json)

## 尚需补齐

- 其余角色及装备的连续动作与原生合成。林冲的站姿头、躯干与脚层由多个原生角色共用，独立绑定、行走、武器挂点和灰色动作伴随层仍待核实。张飞的待机、触发与分层动作仍待完成。关羽和孙悟空的配置给出了独立胜负编号，固定源包和松散资源中均缺对应文件，关联的实际加载路径仍待核实。 [四向合成与原生槽位](../assets/native-client-characters/player-pilot-v1/classics-lin-composite-v4/README.md)
- 原生怪物全态。赤陶罐妖和云角玉犀各有七张原创姿势，指定关卡的 `NPCID` 和 `ImageID` 是独立字段，仍缺登记这两只怪物实际图像号的授权导出。需要核对原生路径、帧序、播放方向与速度。 [怪物绑定所需数据](../assets/creatures/spring-native-npc-binding-inputs-v1/README.md)
- 其余地图静态图元及破坏状态、原生界面状态和对局效果仍需逐项读回，正式分辨率、触屏、教程实速和多角色同屏的视觉验收待完成。 [原生美术覆盖账](native-art-coverage-20261129.md)
