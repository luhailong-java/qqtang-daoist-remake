# 《灵葫大作战》原生美术续批交付

指定客户端为 `QQTang-Local/runtime/client-patched`。本次联合快照静态读回 **5,564 个原生图像资源、9,339 个非空帧位**。使用封包索引、松散资源及原生逐帧解码核对安装结果。113 项仓库测试全部通过。 [联合安装读回与覆盖账](native-spring-art-continuation-installation-20261206.json)

| 范围 | 已安装并读回 |
| --- | --- |
| 地图站立 | 留存地图中有放置记录且源图像可解码的 **609/609** 个图元已覆盖，上一批剩下的 **211** 个全部补齐。收据逐项记录编号、原生路径和安装哈希。 [上一批底账](SPRING_NATIVE_PRODUCTION_ART_20261206.md) · [末批原地配准](../assets/maps/spring-native-standing-continuation-v4/README.md) · [矿洞墙体](../assets/maps/spring-native-final-mine-wall-integration-v1/README.md) |
| 角色动作 | 张飞的六条默认单层动作覆盖 47 帧位，其中待机和触发新增 31 帧位。 [张飞待机和触发](../assets/native-client-characters/player-pilot-v1/classics-zhang-fei-idle-trigger-v1/README.md) 猪八戒已读回 7/7 条普通动作，共 74 帧位。 鲁智深已读回 7/7 条普通动作，共 69 帧位。 [两位角色的原生动作绑定](../assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/README.md) |
| 地图破坏与全选图 | 原生置放中具有正生命期的 **85/85** 条破坏路径和 376 条可选目录使用的 **325/325** 条原生选图路径已读回。两项交付均含可独立核对的帧与哈希。 [破坏与选图文件索引](native-spring-map-dynamic-delivery-20261206.json) · [完整站立文件索引](native-spring-map-standing-delivery-20261206.json) |
| 装备动作 | 素翎鹤翼、兰绢蝶翼、玄纹夜蝠翼、绛霞花翼、碧玉蝉翼的站立与行走覆盖 208 帧位。 [鹤翼和蝶翼](../assets/native-client-world/spring-native-crane-orchid-wings-v1/README.md) · [三套续批翅膀](../assets/native-client-world/spring-native-wearable-wings-continuation-v1/README.md) 六件云游假面站立与行走覆盖 288 帧位。 [六件云游假面](../assets/native-client-world/spring-native-mouth-adornment-motion-v1/README.md) 云庭法袍与曜日符鳞甲站立与行走覆盖 96 帧位。 [云庭法袍与曜日符鳞甲](../assets/native-client-world/spring-native-body-adornment-motion-v1/README.md) |
| 房间界面 | 本轮五批 **299 张选图缩略图**逐张读回，并安装 **10 套聊天背景**。背景切换绑定、原生矩形及对应大背景路径已静态复验。 [原生选图末批](../assets/native-client-ui/spring-native-authored-map-previews-v5/README.md) · [原生聊天房间](../assets/native-client-ui/spring-native-chat-room-scenery-v1/README.md) |

## 上线前仍需完成

- 林冲站走的私有冠巾和脸层候选可通过原生帧位校验。完整人物仍有共享躯干和鞋层露出，需证实人物专用路由及合成，之后再接入。其他角色和装备的剩余动作、分层、武器挂点与动态效果仍需逐项闭环。
- 赤陶罐妖与云角玉犀各有七张原创姿势。已确认创建事件的 `ImageID` 字段位置以及世界角色配置读取顺序。仍需同版本 `battlefield_map1603.xml` 与 `battlefield_map1606.xml` 的授权导出，或对应地图的已解码创建事件，来确认两只怪物各自的实际 `ImageID` 和最终动作文件。 [字段要求](../assets/creatures/spring-native-npc-imageid-static-audit-v2/README.md) · [世界角色取证](../assets/creatures/spring-native-npc-world-route-audit-v1/README.md)
- 原生播放节奏、装备叠放、房间操作和目标分辨率的视觉确认按项目约定由用户在实机完成。当前快照为静态安装验收。
