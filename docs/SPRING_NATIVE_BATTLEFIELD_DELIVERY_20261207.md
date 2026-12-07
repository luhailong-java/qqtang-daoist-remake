# 《灵葫大作战》原生探险与对局验收

## 1603 和 1606 原生怪物

| 关卡与怪物 | 固定版 ImageID | 指定客户端接入结果 |
| --- | --- | --- |
| 1603 赤陶罐妖 `30005` | `69`，6 条一致 | 6 条外观字段改接私有 `86`，追加原创布层 `28601` 的 6 帧静立、24 帧四向行走、8 帧倒地。 [配置与安装](../assets/creatures/spring-native-jar-map-binding-v1/README.md) |
| 1606 云角玉犀 `30014` | `85`，1 条 | 沿用 `85` 与 `18501`，替换 6 帧静立、24 帧四向行走、6 帧倒地。首领面板的 `icon_85.img` 已更新为同一角色造型。 [原生动作](../assets/creatures/spring-native-cloudhorn-rhino-role85-v1/README.md) · [首领头像](../assets/native-client-ui/spring-cloudhorn-rhino-boss-portrait-v1/README.md) |

两个固定版图像号经两套独立读取实现交叉核对。1602 的 `30000`、`30001` 继续使用 `69`。实际客户端另外 48 份探险关卡配置与固定版逐字节一致。1603 回读中除目标六个外观字段，其余解码内容逐字节一致。 [图像号取证](../assets/creatures/spring-native-cloudhorn-rhino-role85-v1/imageid-evidence.json) · [原生配置读取格式](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/internal/game/mapdata/adventure_data.go)

探险清单已核对 49 张地图的 467 次放置，覆盖 97 个 NPCID、67 个 ImageID。150 条可读 DIMG 已登记帧数和方向。两只指定怪物已装入原生源包中存在的独立动作路径；攻击、受击、待机回退和对局时序仍待对应运行状态确认。 [全量绑定账](../assets/creatures/spring-native-exploration-bindings-v1/README.md)

赤陶罐妖的 `21007` 陷阱和生效配方均有同版文件。云角玉犀的 `21027`、`21028` 及 `21029` 的蓄势和命中特效也有记录。`21029` 移动阶段引用的 `effect/siwangliandao.eff` 在固定包中缺失。四向死镰图形已用于竞技踢泡配方，其读取路径由竞技规则和方向触发。 [探险技能路径](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/client/native/docs/adventure-npc-ai-re.md#L296-L339) · [竞技四向死镰选择器](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/scripts/asm/client-platform-effects.asm#L479-L529)

## 换装、对局动画和 UI

- 六款旅行背饰的站走挂点均已修正，12 条路径共读回 288 个帧位。考拉囊和小熊囊在原绘制窗增加固定带。其余四款仅向衣身延伸侧向绘制窗 1–7 像素，原有背饰像素留在原坐标。林冲、赵云和张飞的 576 项侧向遮挡与接触检查通过。 [换装挂点证明](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/README.md) · [四款固定带](../assets/native-client-world/spring-native-travel-lower-straps-v1/README.md)
- 三个固定教程回放核对了 571 个爆点及放泡、受击等事件时钟。原生开场复验了 3 秒内的 61 个样片位置。实机需核对扫光的绘制顺序，尤其是 1.25–1.30 秒的「开战」文字可读性。 [教程时序](../assets/native-client-effects/spring-native-tutorial-cue-timing-v1/README.md) · [开场动效样片](../assets/native-client-ui/spring-native-battle-opening-review-v1/README.md)
- 最新原生 UI 读回匹配 4,210 个已登记图形路径和四项启动资源，包含新首领头像。固定版仍缺九条已声明路径的对应文件。113 项自动测试已通过。 [原生 UI 与缺项记录](../assets/native-client-ui/spring-native-ui-launch-census-v1/README.md)

本轮最终换装安装后的联合静态读回覆盖 5,739 个图形资源、11,610 个有原生像素数据的帧位。 [联合安装读回](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/wide-fit-full-installation-readback.json)

原生对局的角色遮挡、动作实速、首领面板触发及设备端效果按项目约定走实机验收。现有报告的画面由已读回的数据离线组合。
