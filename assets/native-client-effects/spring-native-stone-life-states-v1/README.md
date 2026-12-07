# 《灵葫大作战》原生镇石生命状态

固定版 `Client.exe` 内的 `effect/Stone_Life%d.img` 指向两张散装图。归档中的 `Stone_Life1` 和 `Stone_Life2` 分别与包内 17023、17022 的站立资源逐字节相同。原生 `mapElem.py` 也将这两个图元的 `LifeTime` 分别登记为 1 和 2。本组把已接入这两个包内路径的原创画稿用于对应散装路径，保留原生 40×68 画布、各状态画窗与偏移。两态都在原生画布第 68 行收底。

| 原生路径 | 图中状态与原生画窗 | 原创源图与原生解码 |
| --- | --- | --- |
| `effect/Stone_Life1.img` | 生命 1，石面大面积碎裂，40×52，偏移 `(0,16)` | [碎裂画稿](../../maps/common/pieces/17023-shattered-marker-v2.png) · [原生解码](../../native-client-maps/town-common-v1/decoded/object/mapElem/common/elem23_stand/frame-000.png) |
| `effect/Stone_Life2.img` | 生命 2，石面沿中心开裂，40×55，偏移 `(0,13)` | [开裂画稿](../../maps/common/pieces/17022-cracked-marker-v2.png) · [原生解码](../../native-client-maps/town-common-v1/decoded/object/mapElem/common/elem22_stand/frame-000.png) |

两张画稿沿用同一张已有母图。母图生成时的实传结构参考、两张风格图和一张材料参考见生成回执。本批直接复用已编码的两份原创资源。 [原创母图](../../maps/common/props-a-v1.png) · [母图生成与逐图实传参考](../../maps/common/props-a-v1.png.generation.json)

从仓库根目录运行下列命令。验证包括两张图的安装后解码、二次装配、逐字节恢复，以及执行文件和对象包的一致性。

```powershell
python -B assets/native-client-effects/spring-native-stone-life-states-v1/prepare.py --check --fixture
```

已在隔离目录完成静态读回。正式客户端装配和对局触发待验。四份缺失的同版 `.eff` 配方仍待取证。 [装配清单](manifest.json) · [源路径证据](source-contract.json) · [隔离装配回执](fixture-receipt.json) · [直接配方审计](../../../docs/native-direct-effect-delivery-20261206.json)
