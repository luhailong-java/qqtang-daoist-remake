# 《灵葫大作战》原生美术接入记录 · 2026-12-06

本次按正式客户端可用的美术交付做复验。地图画稿已装入指定 QQTang-Local 目录。独立预览和仅有画稿的图元沿用各自的验收记录。

| 实际接入 | 静态交付证据 |
| --- | --- |
| 17024 蓝焰法器 | 三个原生窗口。放大主体轮廓后重新检查透明边，三相共用主体位置 |
| 17029 青色五芒印 | 四个源帧位，保留原生偏移和第 1、3 位的同图关系 |
| 17025 镇山力印 | 40×40、84×73、111×88 三个原生窗口，补齐蓄光及全亮外焰，保持符盘位置 |
| 8005 竹蒸笼、7005 红锥 | 两个教程回放地图图元，分别覆盖其地图的 16 处和 14 处放置 |
| 1142 沙漠地砖 | 教程一的 185 处地面放置。40×40 原生帧全不透明，两轴接缝逐像素一致 |
| 原生界面 12 像素字库 | 实际安装 `res/GBK12.bmp` 并读回。保留原图备份、两个渲染器和客户端程序，20 个未知私用码位仍显示缺字框 |

地图追加包都通过独立试装、重复安装和字节级回滚。每次实际安装都复查了全部既有图形清单。最新合计 4,615 条图形资源、6,986 个非空帧位，其中 1,116 条包内资源、3,499 条松散资源。字体有独立回执。 [蓝焰与青印读回](../assets/maps/spring-native-ritual-overlay-v1/installation-receipt.json) · [镇山力印读回](../assets/maps/spring-strength-seal-native-v1/installation-receipt.json) · [两项教程道具读回](../assets/native-client-ui/spring-native-tutorial-map-art-v1/installation-receipt.json) · [沙漠地砖读回](../assets/maps/spring-native-desert-floor-1142-v1/installation-receipt.json) · [字体读回](../assets/native-client-ui/spring-gbk12-native-overlay-v1/installation-receipt.json)

镇山力印的外焰实际使用 OpenAI API 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst`、`max` 生成，输入为项目原创的全亮符盘。 [原生预览](../assets/maps/spring-strength-seal-native-v1/native-contact.png) · [实际参考图](../assets/maps/spring-festival-mountain-strength-seal-v1/strength-seal-peak.png) · [生成回执](../assets/maps/spring-strength-seal-native-v1/fx-master-v1.png.generation.json)

## 上线尚缺

- **角色和装扮**。原生角色仍需填齐动作、方向和部件。林冲的共享足和专属腿窗已精确查出，长枪实际图层和手挂点仍缺证据。 [原生角色窗口](CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.md)
- **探险怪物**。赤陶罐妖、云角玉犀的十四张原创动作已核对。已确定两份关卡配置分别读取怪物身份和图像编号。取得这两行的实际图像编号前，动作资源无法可靠绑定到指定客户端。 [查找合同](../assets/creatures/spring-native-npc-resource-contract-v1/README.md)
- **地图、教程及原生界面**。现有 45 项地图多帧画稿里，已有 22 项的 130 个记录帧位可通过候选资源路径匹配到原生安装记录。三张教程地图的 29 个站立图元中已有 16 个换用自有画稿，其余 13 个及七个已找到的爆毁资源仍保留源素材。既有教程缩略图、启动和加载媒体有实际静态读回记录。 [前批多帧清单](SPRING_FESTIVAL_ART_RELEASE_GATE_20261206.md) · [教程接入前的资源矩阵](../assets/native-client-ui/spring-native-tutorial-map-art-v1/map-prerequisites.json) · [教程回放取证](SPRING_FESTIVAL_NATIVE_TUTORIAL_AND_SEAL_20261206.md)
- **正式运行画面**。对局触发、速度、遮挡、字体可读性及桌面和触屏界面仍待验收。项目约定由用户在实际客户端验收画风、实速和界面效果。
