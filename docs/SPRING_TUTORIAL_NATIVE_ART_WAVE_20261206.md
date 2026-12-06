# 原生教程回放美术与地砖接入 · 2026-12-06

三张回放地图已核实的 36 条图元资源全部装入指定 QQTang-Local 原生客户端。下表按固定回放地图和资源路径计数。三个回放文件及对应地图的原始哈希均一致。

| 回放 | 换用自有美术的站立资源 | 换用自有美术的爆毁资源 |
| --- | ---: | ---: |
| 教程一，沙漠 | 8/8 | 3/3 |
| 教程二，抢包山 | 12/12 | 4/4 |
| 教程三，炸弹 | 9/9 | 0/0 |

沙漠本轮补上两种果盆、朱砖、红鼓、仙人掌、长条嵌饰，以及金砖、朱砖和红鼓三套爆毁。抢包山补齐三条站立资源和四套逐帧爆毁。炸弹地图补齐两组看台、左球门及四帧角旗。 [沙漠原生预览](../assets/maps/spring-native-tutorial-desert-completion-v1/native-preview.png) · [抢包山爆毁预览](../assets/maps/spring-native-tutorial-bun-completion-v1/break/native-break-review-2x.png) · [炸弹地图预览](../assets/maps/spring-native-tutorial-bomb-completion-v1/native-contact.png)

另外装入沙地、浅深城镇铺石、矿洞石和草地六条 40×40 原生地砖资源，覆盖 97 张地图中记录的 17,985 处地面放置。六帧均逐像素不透明，两轴接缝在原生解码后完全相合。 [地砖铺贴预览](../assets/maps/spring-native-shared-floor-completion-v1/repeat-preview.png)

本轮实际追加 26 条地图资源、47 个非空帧位。最新客户端累计读回 4,641 条图形资源、7,033 个非空帧位。五个追加包分别通过隔离试装、重复安装、字节级回滚和实际安装后的全量已安装图形读回。 [抢包山站立](../assets/maps/spring-native-tutorial-bun-completion-v1/standing/installation-receipt.json) · [抢包山爆毁](../assets/maps/spring-native-tutorial-bun-completion-v1/break/installation-receipt.json) · [炸弹](../assets/maps/spring-native-tutorial-bomb-completion-v1/installation-receipt.json) · [沙漠](../assets/maps/spring-native-tutorial-desert-completion-v1/installation-receipt.json) · [最新累计读回](../assets/maps/spring-native-shared-floor-completion-v1/installation-receipt.json)

林冲四向站姿的私有脸层和衣领层已补齐相接像素。左向发冠的九个越窗像素重新配准后，四向都通过原生窗口、偏移和帧头校验。两组供完整角色合成接入。 [脸层与衣领预览](../assets/native-client-characters/player-pilot-v1/classics-lin-neck-collar-v3/collar-comparison.png) · [发冠预览](../assets/native-client-characters/player-pilot-v1/classics-lin-hair-registration-v3/left-crown-comparison.png)

新绘的抢包山爆毁、沙漠果盆和两张沙漠爆毁母图均使用 OpenAI API 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst`、`max`。参考输入随各组画稿说明和实际回执保存。 [抢包山生成回执](../assets/maps/spring-native-tutorial-bun-completion-v1/break/break-atlas-v1.png.generation.json) · [沙漠实际参考及回执](../assets/maps/spring-native-tutorial-desert-completion-v1/README.md)

## 上线验收仍缺

- 原生角色和装备的完整动作及合成仍需补齐。林冲还需解决共享脚层和长枪挂点，再进行整套联验。 [共享脚层与挂点证据](CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.md)
- 原生怪物仍需查出关卡配置中的实际图像编号，再将已有原创动作绑定到对应资源、方向和时序。 [原生怪物资源证据](../assets/creatures/spring-native-npc-resource-contract-v1/README.md)
- 其余地图、原生界面、教程中的角色与特效表现仍有待完成项。原生回放的触发、播放节奏及界面画面按项目约定需要实机验收。 [整款原生接入记录](SPRING_FESTIVAL_NATIVE_INTEGRATION_20261206.md)
