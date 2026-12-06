# 赤陶罐妖与云角玉犀原生接入输入

赤陶罐妖（30005）和云角玉犀（30014）各有七张原创透明动作图。两套图的源图集、单帧 SHA-256、切片矩形和共同脚底锚点已核对，可供逐帧配准。两套画稿都保留 384 × 384 RGBA 原始输出和左上坐标 `(192, 361)` 的接地点。图集与回放的时间按画稿自己的预览合同记录，原生客户端时序仍待查证。 [动作输入清单](art-inputs.json)

| 地图与实体 | 已有原创姿势 | 原生关卡配置 |
| --- | --- | --- |
| 1603 / 赤陶罐妖 30005 | [静立](../spring-terracotta-jar-states-v1/idle.png)、[行走 A](../spring-terracotta-jar-states-v1/walk-a.png)、[行走 B](../spring-terracotta-jar-states-v1/walk-b.png)、[压低](../spring-terracotta-jar-states-v1/brace.png)、[接触](../spring-terracotta-jar-states-v1/bump.png)、[受击](../spring-terracotta-jar-states-v1/hurt.png)、[败退](../spring-terracotta-jar-states-v1/defeat.png) | `config/battlefield_map1603.dat`，1033 字节，客户端声明解码后 14,433 字节 |
| 1606 / 云角玉犀 30014 | [站立](../spring-cloudhorn-rhino-states-v1/stand.png)、[行走 A](../spring-cloudhorn-rhino-states-v1/walk-a.png)、[行走 B](../spring-cloudhorn-rhino-states-v1/walk-b.png)、[蓄势](../spring-cloudhorn-rhino-states-v1/anticipate.png)、[接触](../spring-cloudhorn-rhino-states-v1/contact.png)、[受击](../spring-cloudhorn-rhino-states-v1/hit.png)、[败退](../spring-cloudhorn-rhino-states-v1/defeated.png) | `config/battlefield_map1606.dat`，627 字节，客户端声明解码后 5,614 字节 |

两份 `.dat` 的本机字节均与固定 v1.3.4 归档 SHA-256 一致。本机发布目录、项目材料、现有日志和上游固定提交均未找到这两份配置的 XML 导出或包含实体身份及图像号的表。上游探险规则的表源 `runtime/analysis/decoded-client-config/battlefields.csv` 位于忽略的运行目录。随版 `adventure-rules.json` 只提供相应实体及战斗掉落信息。上游公开的解码入口依赖运行中的客户端进程，本轮取证在静态文件内完成。 [原生字段证据](../spring-native-npc-resource-contract-v1/README.md) · [上游探险规则](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/configs/adventure-rules.json#L1-L12) · [上游忽略规则](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/.gitignore#L11-L22)

原生关卡的实际 `ImageID`、世界动作文件、方向及速度仍未确认。已知的 Boss 界面头像按自己的数字资源选择，世界动作绑定还需要对应的读取入口。 [Boss 界面头像证据](../../../docs/NATIVE_CLASSICS_PORTRAITS_20261129.md) · [世界动作样本边界](../../maps/exploration/creatures/motion-contract/README.md)

## 静态复验

```powershell
python -B assets/creatures/spring-native-npc-binding-inputs-v1/check.py --client-root $clientRoot --archive .artifacts/reference-inputs/QQTang-Local-v1.3.4.zip
```

取得与已固定 .dat 相配的授权完整导出后，将 `battlefield_map1603.xml` 和 `battlefield_map1606.xml` 放入独立目录，再把该目录传给 `--export-dir`。命令核对导出字节数，并从 `NPCInfo` 中读取目标实体。缺字段、任一文件缺失、同一身份的图像号互相冲突都会停止核验。输出登记 XML 哈希、图像编号和同一实体的匹配记录数；世界动作路径仍需按编号另外核对。
