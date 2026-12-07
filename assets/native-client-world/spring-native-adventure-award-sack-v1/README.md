# 探险掉落 Item92 春节礼袋

探险配置 `adventure-rules.json` 的 `npc_drop_pools[11].normal_items[7]` 登记了 Item92。原生物品表把它映射到 `npack9`。本次给角色背部的红绸礼袋绘制金桂纹、翡翠系绳和玉珠，使穿戴时的礼袋与原有背包图标一致。[路由证据](routing-evidence.json)

| 原生资源 | 帧序 |
| --- | --- |
| `object/npack/npack9_stand.img` | 东、北、西、南各 6 个位置 |
| `object/npack/npack9_walk.img` | 东、北、西、南各 6 个位置 |

两条路径共用一个动画文件。每条路径保留 24 个非空位置、13 个不同帧、原有重复拍和三组东西镜像。24 个位置沿用原生 100 × 100 画布、挂点和帧尺寸。绘制层级沿用北向 95、南向 0、左右 85。[四向原生帧](native-contact.png) · [部署清单](stock-overlay/manifest.json)

## 实际生图参考

| 文件 | 用途 |
| --- | --- |
| [已登记的 Item92 图标](../../native-client-ui/npack-extra-v1/decoded/res/uiRes/icon/npack/npack9/000.png) | 锁定物品身份、轮廓和配色 |
| [Item92 高清原画](../../native-client-ui/npack-extra-v1/painted-cells/class-003.png) | 复用红绸、金桂纹和翡翠系绳的细节 |
| [福豚锦囊原生帧](../spring-native-travel-backpack-motion-v1/1553/native-contact.png) | 参照项目内穿戴背饰的描边、转向和步态幅度 |

[十格动画原画](master.png) · [实际调用和图像哈希](master.png.generation.json) · [提示词](prompt.txt)

## 验收

`python -B prepare.py --check --fixture` 重建并逐字节核对输出。隔离的 1.3.4 客户端数据通过安装、48 个位置解码复验、重复安装和精确还原，原可执行文件、资源包及索引、图标和层级配置的哈希均通过核对。客户端内画面待实机目验。[隔离验收回执](stock-overlay/fixture-receipt.json)
