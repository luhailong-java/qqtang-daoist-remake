# 16110 探险玉冠树

玉冠树覆盖十张探险地图第 1 层的 3,211 处摆放。正式资源使用本项目原有的圆润玉冠、树皮和根部画稿。原生查表指定 `imageID = 16110`，固定包中对应 `object/mapElem/exploration/elem110_stand.img` 一个 DIMG，无同指针资源或同基名动作资源。 [实际地图清单](source-geometry.json)

| 文件 | 用途 |
| --- | --- |
| [原生解码](native-00.png) | 52 × 62 客户端原比例 |
| [双底预览](native-contact.png) | 米白和墨绿底的 2 倍检查 |
| [原生 DIMG](elem110_stand.img) | 可装入当前客户端资源包的单帧 |
| [原有同 ID 画稿](../exploration/pieces/16110-exploration-v1.png) | 208 × 248 RGBA，提供树冠、枝干及根部 |
| [既有母图生成记录](../exploration/batch-07/sheet-v1.png.generation.json) | 实传历史参考及用途 |

保留原生 68 字节文件头、图像偏移 `[1,3]`、地图图元偏移 `[5,22]` 和一格地物定义。原生读回的两档透明轮廓都与原帧外接框相等，低阈值下可见面积增加 1.0%，高阈值下可见面积减少 1.1%。 [画稿来源](../exploration/pieces/16110-exploration-v1.png.source.json) · [编码及画面证据](manifest.json)

隔离夹具在固定原包上验证一次替换、3,481 条其他索引保持、包文件前缀保留、重复安装与字节级回滚。实际安装前可以将同一验证在指定客户端数据的快照上重放。 [原包夹具](jade-tree-fixture-overlay-v1/fixture-receipt.json)

玉冠树已装入指定 QQTang-Local 客户端，重复安装确认状态正确。联合读回 4,658 个图形资源和 7,089 个非空帧位，原包前缀和客户端程序通过字节核对。探险场景中的遮挡与可见性待实机验收。 [客户端回执](installation-receipt.json)

在仓库根目录使用配有 Pillow 13.0 的 Python 执行：

```powershell
python -B assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py --check --fixture
```
