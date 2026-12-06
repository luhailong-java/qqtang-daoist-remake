# 探险怪物创建事件与角色资源入口

固定 QQTang-Local v1.3.4 客户端从战斗配置的 `NPCInfo` 读取 `NPCID` 与 `ImageID`。本轮复核确认，创建检查器把每条 72 字节的完整记录复制进原生事件 `0x138C`，并交给本地消息处理器。已解码的内部消息体先存 4 字节记录数，随后按 72 字节一条连续存放记录。两个字段均为小端整数，在单条记录内的偏移分别为 4 和 32。地图号需由同一录制或导出的关卡证据确定。 [字段与指令证据](world-route.json)

世界怪物构造器读取记录偏移 32 的低字节，将外观索引写入对象偏移 `0x394`。共享角色显示工厂用外观索引创建显示对象，角色配置读取入口先尝试 `object/player/player%d.cfg`，文件打不开时再尝试 `object/player/player%d.ini`。怪物具体初始化路径的部分指令受保护。两条目标记录的图像值、各动作最终使用的 DIMG、分层、方向及帧序仍待原生资源证据确认。 [静态复核脚本](prepare.py)

| 关卡 | 实体 | 实际 ImageID | 原生输入 |
| --- | --- | --- | --- |
| 1603 | 赤陶罐妖 30005 | 待确认 | `battlefield_map1603.dat`，声明解码 14,433 字节 |
| 1606 | 云角玉犀 30014 | 待确认 | `battlefield_map1606.dat`，声明解码 5,614 字节 |

可用同版授权导出的 `battlefield_map1603.xml` 和 `battlefield_map1606.xml` 验证记录。在 `NPCInfo` 中核对目标身份、完整 `ImageID` 和重复实例的一致性。已留存的同版授权回放或事件记录也可用于核对，需能取得该关卡的已解码原生创建消息体。上表布局适用于客户端内部消息体。回放容器及传输格式要单独核验。 [现有 XML 导出核验](../spring-native-npc-binding-inputs-v1/README.md)

上游固定提交的探险规则保留目标实体的掉落和战斗参数。其来源表 `runtime/analysis/decoded-client-config/battlefields.csv` 在上游忽略的运行目录中。公开 v1.3.4 发布只列出一个本地运行包，本地包内只找到两份对应的编码配置。 [上游规则](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/configs/adventure-rules.json) · [发布附件](https://github.com/kuuhaku1314/qqtang/releases/tag/v1.3.4)

从仓库根目录运行 `python -B assets/creatures/spring-native-npc-world-route-audit-v1/prepare.py --check` 可复验报告和内部消息体解析。附加 `--verify-client <目录或 Client.exe>` 或 `--verify-archive <固定归档>` 可只读核对程序哈希、指令窗口、调用目标与角色配置路径。
