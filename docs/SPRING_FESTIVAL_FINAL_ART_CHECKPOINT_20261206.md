# 春节美术交付与全量验收进度

## 独立版

独立发行包包含 616 个运行文件。113 项自动测试通过。513 张 PNG 与 APNG 经成包的 HTTP 路径逐图比对并核对 MIME，ZIP 内的 616 个文件均与构建输出一致。ZIP SHA-256 为 `c031ca9309f83f2101c57b8c16ca6360df6b6e27cc712c18f663cfd07af03868`。 [运行文件逐项清单](../release-file-list.json) · [对局和界面逐项装配](SPRING_FESTIVAL_RUNTIME_COVERAGE_20261206.md)

- 关羽、林冲、孙悟空、赵云的东、北、西、南跑步、放泡、受击恢复和离场共 64 条，208 个帧位。画面从相应对局事件取得朝向，人物共用脚底锚点。 [逐帧路径、尺寸与时长](../assets/characters/classics-battle-motion-timelines-v1/manifest.json)
- 四位角色的入泡、困中和出泡各有独立原画。泡体保留读秒，角色在同一位置获救时播出泡动作。 [关羽入泡](../assets/characters/classics-guan-yu-bubble-capture-v1/README.md) · [林冲入泡](../assets/characters/classics-lin-chong-bubble-capture-v1/README.md) · [孙悟空入泡](../assets/characters/classics-sun-wukong-bubble-capture-v1/README.md) · [赵云入泡](../assets/characters/classics-zhao-yun-bubble-capture-v1/README.md)
- 四位角色的胜利与落败图共八段和 24 帧。同一张结算窗口保留原有输赢徽章及成绩。合作探险失败使用落败画面，平局仍按平局显示。 [首尾帧](../assets/characters/classics-result-poses-v1/README.md) · [实际结算入口与源图路径](../src/result-art.js)
- 关羽抱包、林冲推箱、孙悟空踢泡和赵云持针自救各按对应玩法触发，使用 20 个原有方向画稿。「普通竞技图解」同时启用放泡、营救和持针三张教程图。 [关羽抱包](../assets/characters/classics-guan-yu-carry-bun-v1/README.md) · [林冲推箱](../assets/characters/classics-lin-chong-box-push-v1/README.md) · [孙悟空踢泡](../assets/characters/classics-sun-wukong-soccer-kick-v1/README.md) · [赵云持针](../assets/characters/classics-zhao-yun-needle-escape-v1/README.md) · [教程画稿与用途](../assets/native-client-ui/spring-tutorial-bubble-art-v1/README.md)
- 原创灯桥启动画面按视口选取三种构图之一，进度条按实际资源就绪和会话恢复更新。个别资源加载失败时进入游戏并显示提示。 [三个画幅和进度条逐图入口](../assets/ui/spring-festival-entry-controls-v1/README.md)

## 原生客户端

- 大厅房间卡、玩法筛选和选图处已替换 35 个图标，覆盖 19 类。三张常用房间选图同步换用原创缩略图。 [玩法图标原尺寸预览](../assets/native-client-ui/spring-native-map-mode-select-v1/contact.png) · [三张选图与实际参考](../assets/native-client-ui/spring-replay-map-previews-v1/REFERENCE_IMAGES.md)
- 本轮已装入猪场障碍、雪地地砖和障碍、探险玉冠树、田野和水域道具、夺宝宝箱与云水玉砖及 12 项常驻摆件。固定安装快照累计 4,773 个图形资源、7,382 个非空帧位。 [原生快照与逐批回执](native-spring-map-props-live-wave-20261206.json)
- 随后装入矿洞镶边、练习水面和地砖、城镇朱砂鼓、沙漠云纹石，以及原生比赛整幅场地和门楼。比赛组装入后的静态读回覆盖 4,793 个图形资源、7,462 个非空帧位。 [矿洞与练习地图](../assets/maps/spring-native-mine-practice-floor-v1/installation-receipt.json) · [鼓与云纹石](../assets/maps/spring-native-town-drum-desert-cloudstone-v1/installation-receipt.json) · [比赛场最终读取](../assets/maps/spring-native-match-ground-v1/installation-receipt.json)
- 再装入两批 48 件常驻景物，139 张关联地图文件保持源哈希。该次静态快照累计 4,845 个图形资源、7,526 个非空帧位。 [逐图用途与实际路径](../assets/maps/spring-native-stationary-production-v2/README.md) · [24 项优先景物回执](../assets/maps/spring-native-stationary-production-v2/primary/installation-receipt.json) · [24 项补充景物回执](../assets/maps/spring-native-stationary-production-v2/detail/installation-receipt.json)
- 装完这两批后，固定地图样本中 609 个有摆放及原生站立路径的编号里，391 个有安装读回，总计 149,020／163,296 个占地格位。具备破坏路径且生命周期为正的 85 项中，17 项有安装记录。 [地图口径](native-spring-map-props-live-wave-20261206.json) · [常驻图元与剩余关联项](../assets/maps/spring-native-stationary-production-v2/selection.json)

## 全量上线验收

原生客户端仍缺其余地图与装扮动作、探险怪物正式绑定，以及全流程的实机画面和目标设备检查。赤陶罐妖、云角玉犀已有 14 张原创动作，当前取证仍缺地图 1603、1606 的授权配置导出，无法确定两者的实际原生图像编号。矿洞边界下一组涉及额外五个关联图元与 281 个跨组接点，需要作为同一组核对原有透明间隔。 [怪物接入输入](../assets/creatures/spring-native-npc-binding-inputs-v1/README.md) · [矿洞接点证据](../assets/maps/spring-native-mine-boundary-junctions-v1/README.md) · [全量接入缺项](SPRING_FESTIVAL_NATIVE_INTEGRATION_20261206.md)
