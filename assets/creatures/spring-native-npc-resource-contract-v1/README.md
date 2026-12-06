# 原生探险怪物资源查找取证

赤陶罐妖和云角玉犀各有七张原创动作图。这次核实了两者的关卡配置入口，并确认原生配置分别存储怪物身份 `NPCID` 和图像编号 `ImageID`。地图编号、配置清单、客户端指令引用及十四张动作图的哈希均已复验。

| 本项目外观 | 探险实体 | 地图 | 原生战斗配置 | 客户端声明解码尺寸 |
| --- | --- | --- | --- | --- |
| [赤陶罐妖](../spring-terracotta-jar-states-v1/README.md) | 30005 | 1603 / pve03_8.map | config/battlefield_map1603.dat | 14,433 字节 |
| [云角玉犀](../spring-cloudhorn-rhino-states-v1/README.md) | 30014 | 1606 / pve06_8.map | config/battlefield_map1606.dat | 5,614 字节 |

固定 `Client.exe` 为 SHA-256 `670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74`。客户端的战斗场景初始化使用 `config/battlefield_map%d.dat`，并将路径传给战斗配置管理器。怪物配置中两个字段由同一个读取函数解析，随后分别存到记录的字节偏移 4 和 32。客户端用于界面传递的 `PVENPC_INFO` 也分别登记身份和图像编号。服务端探险配置的 `boss_id` 用于匹配战斗实例的掉落组。 [固定服务端探险规则](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/configs/adventure-rules.json) · [掉落组协议](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/protocol/game/pve_boss.go#L8-L34)

原生 1603 和 1606 配置里这两行的实际图像编号仍待取证。需要取得这两份固定配置的授权解码结果，核对同一条记录的 `NPCID`、`ImageID` 与重复实例的一致性，再核实图像编号实际选择的动作文件、方向顺序和时序。上游规则列出了本地生成的配置表来源，上游版本库排除了其所在的运行目录。另有 `config/pvedata.dat`，其已查到的读取入口使用 `PVEDATA/point` 计算经验百分比。清单保留身份与动作缺项，以及可核对的原生输入哈希和地址。 [清单](manifest.json) · [上游规则来源](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/configs/adventure-rules.json#L1-L8) · [上游忽略规则](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/.gitignore#L11-L22)

```powershell
python -B assets/creatures/spring-native-npc-resource-contract-v1/prepare.py --check
python -B assets/creatures/spring-native-npc-resource-contract-v1/prepare.py --check --archive .artifacts/reference-inputs/QQTang-Local-v1.3.4.zip
```
