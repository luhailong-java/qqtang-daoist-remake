# 探险怪物图像编号复核

固定 QQTang-Local v1.3.4 社区样本的怪物表分别读取 `NPCID` 与 `ImageID`。两个值写入同一条记录的不同字段。固定程序在任一字段读取失败时走同一个失败分支并返回零。按物品路径后缀或实体编号填写图像编号缺少依据。 [数值取证与源文件哈希](static-audit.json) · [既有动作和字段合同](../spring-native-npc-resource-contract-v1/README.md)

| 关卡 | 原创怪物 | 固定配置 | 编码字节 | 声明解码字节 |
| --- | --- | --- | ---: | ---: |
| 1603 | 赤陶罐妖 `30005` | `config/battlefield_map1603.dat` | 1,033 | 14,433 |
| 1606 | 云角玉犀 `30014` | `config/battlefield_map1606.dat` | 627 | 5,614 |

固定归档的 49 份关卡配置与 1 份经验配置同用首字节 `A2`。两份目标配置均未在有限的 zlib、raw deflate 和 gzip 格式探测中得到声明长度的流。上游固定版本的两个公开解码入口依赖已初始化的 32 位客户端进程。静态复核到此仍缺两条实际 `ImageID`。 [上游文件解码入口](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/tooling/winlaunch/client_file_decode_windows.go) · [上游资源解码入口](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/tooling/winlaunch/client_resource_decode_windows.go)

从项目根目录执行 `python -B assets/creatures/spring-native-npc-imageid-static-audit-v2/prepare.py --check` 可核对记录与已提交美术输入清单。加 `--verify-source` 可从固定本地归档复验文件、字段分支和有限格式探测。取得同版授权导出的 `battlefield_map1603.xml` 和 `battlefield_map1606.xml` 后，已有的导出检查会核对字节数、字段和重复记录。确认图像编号后仍要核对实际动作路径、朝向与帧序。 [授权导出核对](../spring-native-npc-binding-inputs-v1/README.md)
