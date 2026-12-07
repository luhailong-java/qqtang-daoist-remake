# 云角玉犀原生角色 85 世界动作

QQTang-Local v1.3.4 固定归档中，1606 关的云角玉犀 `NPCID 30014` 对应 `ImageID 85`，49 份探险关卡配置的 467 条记录中仅此一条使用角色 85。该版本只有 `player85.ini` 使用衣装 `18501`。另一个目标赤陶罐妖 `NPCID 30005` 对应 `ImageID 69`，它与 1602 的两种怪物共用角色号，原包的衣装 `16901` 还被角色 112 共用。 [最小字段证据](imageid-evidence.json)

| 原生路径 | 方向与帧数 | 原创来源 |
| --- | --- | --- |
| `object/cloth/cloth18501_stand.img` | 1 向 6 帧 | 前侧静立与呼吸 |
| `object/cloth/cloth18501_walk.img` | 4 向 24 帧 | 右侧、后侧、左侧、前侧行走 |
| `object/cloth/cloth18501_die.img` | 1 向 6 帧 | 受击、倒地、收束与淡出 |

保留 100 × 100 画布、每帧原生窗口和偏移、像素模式、重复序列及容器的其他字节。原包目录只有上述三个 `cloth18501` 动作文件。`trigger`、`win`、`cry`、`lose` 和 `wait` 的原有配置与运行回退另待对局观察。首领头像按独立 UI 路径加载。 [实际解码对照](native-motion-review.png) · [逐帧资产清单](manifest.json)

两次独立调用使用公开的只读关卡格式实现。两份输入的原档哈希、声明展开字节数和实际展开字节数一致，换行规范化后的长度和哈希一致。候选包仅存必要字段与校验值。 [Python 格式参考](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/client/native/tools/decrypt_pve.py#L47-L74) · [Go 格式参考](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/internal/game/mapdata/adventure_data.go#L19-L51)

在仓库根目录执行离线复验。

```powershell
python -B assets/creatures/spring-native-cloudhorn-rhino-role85-v1/prepare.py --check --verify-source
```
