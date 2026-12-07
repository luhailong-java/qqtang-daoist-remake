# 林冲旅行背饰挂点验收

根据原生道具表选定六个真实装备 ID，用当前林冲的八层站走图、背饰 DIMG 的逐帧偏移和客户端图层顺序重放 288 个装备位置。左右向背饰 Z 值为 85，背向为 95，正向为 0。站姿按同一朝向搭配背饰六个帧位。走路按同朝向、同帧位取样。 [六款装备逐向挂点预览](equipped-travel-anchor-review.png) · [逐帧距离和遮挡数据](travel-anchor-evidence.json)

挂点以衣身和背饰的不透明像素度量，比较 A32 和 A128 两个阈值。从背饰区域逐像素作八邻域膨胀，记录到衣身边缘的最小距离，接触或重叠对应 0–1 像素。固定原包的角色与背饰按同一方法比较。

| 道具 ID | 原生背饰 | 原始侧向脱离 | 当前侧向脱离 | 绘制窗无法触达 |
| --- | --- | ---: | ---: | ---: |
| 1169 | 蹴云圆囊 | 0 | 23 | 20 |
| 1329 | 月兔行囊 | 0 | 19 | 18 |
| 1330 | 云栖考拉囊 | 0 | 20 | 0 |
| 1331 | 山灵小熊囊 | 0 | 1 | 0 |
| 1553 | 福豚锦囊 | 0 | 24 | 20 |
| 3027 | 灵酪甜筒囊 | 6 | 22 | 22 |

各行统计 24 个侧向位置，按 A128 判定。最后一列按背饰整张原生绘制窗计算，其中四款的部分姿态要先调整挂点或绘制窗，单靠重绘窗内像素无法接到现有衣身。

考拉囊和小熊囊使用原画取色补绘短固定带。96 个候选站走位置完成离线重放，48 个侧向位置全部通过 A128 接触检查。容器头、偏移、别名和左右镜像保持一致，正背图像沿用现有帧。逐帧检查头部没有新增遮挡，侧身衣料仍可读。 [修正预览](corrected-side-attachment-review.png) · [四路径候选清单](fit-manifest.json) · [固定带逐帧验收](fit-evidence.json)

两个背饰是跨角色共享的装备。候选清单以当前已部署的原创散文件为输入，每个背饰的站走两条路径共用同一份 DIMG。候选实机换装、动作播放和其他角色穿戴效果仍待视觉验收。

## 安装验证

[四文件安装清单](fit-manifest.json) 的输入哈希指向已经部署的原创背饰。隔离测试使用相同的四个输入字节，走通正式安装工具的预检、首次安装、重复安装和精确还原。其余八个背饰文件、包索引、资源包和程序文件的哈希均保持一致。 [隔离安装结果](fit-fixture-receipt.json)

安装后，[十二路径接续清单](travel-backpack-anchor-fit-live-v2/manifest.json) 仍引用原生来源合同。它保留全部原始来源哈希，更新四个修正图、其输出哈希和逐帧 PNG。标准客户端读回中用此清单接替原旅行背饰清单。刷新本地整包快照时，可向 `linghu-extend-current-art-snapshot.py` 传入 `--manifest-successor` 和[选择清单](snapshot-successor.json)的路径。选择器逐条核对十二个当前散文件和包索引重名，再替换上一版在快照中的位置。

在仓库根目录依次运行以下命令，使用专用客户端路径。命令只读实际客户端，可附加 `--check` 核对已导出的证据、候选和隔离安装结果。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/prepare.py --client <client-patched>
python -B assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/prepare-fit.py --client <client-patched>
python -B assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/prepare-install.py --client <client-patched>
```

## 其余四款背饰的接续安装

蹴云圆囊、月兔行囊、福豚锦囊和灵酪甜筒囊的侧窗向角色一侧拓宽 1–7 像素。新增固定带仅位于新列的原生 Y 64–72。原像素保留在相同角色坐标，正背帧、画布、帧数、像素模式、重复帧和左右镜像保持一致。 [原创固定带与接触证据](../../../native-client-world/spring-native-travel-lower-straps-v1/geometry-evidence.json)

[八路径事务](wide-side-fit-transaction-v1/manifest.json)通过隔离预检、首次安装、重复安装和还原，同时验证了未经授权的窗口变化会被拒绝。[十二路径 v3 清单](travel-backpack-anchor-fit-live-v3/manifest.json)沿用原始来源合同，完整解码 288 个帧位。实际安装后，快照刷新使用 `--manifest-successor` 和[八路径接续选择清单](wide-snapshot-successor.json)。 [隔离验收](wide-fit-fixture-receipt.json)

在仓库根目录运行 `python -B assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-travel-anchors-v1/prepare-wide-install.py --check --client <client-patched>` 可复验安装合同及隔离事务。
