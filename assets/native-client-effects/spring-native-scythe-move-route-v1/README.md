# 探险死镰移动特效的原生路径

1606 关有五条 NPCID 30013、ImageID 84 的放置使用技能 21025。首领 NPCID 30014、ImageID 85 的一条放置使用技能 21029。两个技能都在道具表的 `MoveState.AnimID` 登记 `siwangliandao.eff`。移动类型均为 0，速度字段为 300，最大移动距离字段分别为 10 和 5。固定版及当前客户端的道具表哈希一致。 [逐项证据](route-evidence.json)

固定客户端的移动渲染代码按方向 0、1、2、3 选择 `_RIGHT`、`_UP`、`_LEFT`、`_DOWN`。它查找文件名最后一个点，将方向后缀插入扩展名前，接上 `effect\` 后交给实际特效加载器。四个方向的配方均已在当前客户端读回。各配方有两条轨道，主刀光取已安装的原创 `magic0093`，横向风带取 `magic0096`，纵向取 `magic0097`。时间键结束于 740 ms，实际命中和结束节奏由对局内移动行为决定。 [道具移动阶段的上游说明](https://raw.githubusercontent.com/Fireblossom/qqtang/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/client/native/docs/adventure-npc-ai-re.md)

固定包和当前客户端都没有无后缀配方。普通四向移动会请求现存的有后缀文件。非四向编号会保留基础文件名，缺少目标格时终点仍为起点。是否有这两个技能携带非四向编号和有效目标格进入移动阶段，要以实机记录确认。这批完成路径及已装图形核对。

在仓库根目录运行 `python -B assets/native-client-effects/spring-native-scythe-move-route-v1/verify.py --check` 可复验。附加 `--verify-client` 和指定客户端路径可核对现用配置、四个配方和三套原创图形。脚本只读客户端。
