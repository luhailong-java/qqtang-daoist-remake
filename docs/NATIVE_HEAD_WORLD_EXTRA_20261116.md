# 十五件头饰原生候选转换

2026-11-16。已将现存15件完整世界画稿导出为30份原生stand／walk IMG、636个非空原位置、149份独立解码PNG。716份来源证据核哈希，`--check`字节重放通过。原20件world-art及绘画PNG保持原SHA；没有调用图像模型、安装客户端或修改统一包。[清单](../assets/native-client-heads/world-extra-v1/manifest.json) · [浅深底联系图](../assets/native-client-heads/world-extra-v1/contact-native-light-dark.png)

| 物品ID | 每个状态的原位置 | 原生状态资源 |
|---|---:|---:|
| 42 | 2 | 2 |
| 44 | 24 | 2 |
| 54 | 4 | 2 |
| 138 | 24 | 2 |
| 236 | 24 | 2 |
| 1246 | 24 | 2 |
| 1248 | 24 | 2 |
| 1296 | 24 | 2 |
| 1311 | 24 | 2 |
| 1312 | 24 | 2 |
| 1354 | 24 | 2 |
| 1368 | 24 | 2 |
| 1369 | 24 | 2 |
| 1538 | 24 | 2 |
| 1539 | 24 | 2 |

每件stand／walk均重新对固定ZIP核原字节别名。每帧使用完整已注册四倍RGBA画布整体降采样，原顺序、重复、尺寸、模式、原始偏移与全部非像素字节保留。独立调用安装器的几何验证覆盖30资源，逐位解码核636位，原像素相同的各类保持自有像素相同；没有库存适配或缺帧静态填充。

原有警告继续保留：`native head-layer origin, sign and actor attachment unverified`、`per-frame source phase, silhouette and alpha edges await review`、`source timing not supplied; do not invent frame duration`。这些没有数值验收阈值，均待证。另有`visible aspect differs by more than 10%`，阈值为相对偏差0.10，实际超限如下：

| 物品ID | 原帧位置 | 相对宽高比偏差 | 阈值 |
|---|---:|---:|---:|
| 1354 | 9 | 0.11793957590542314 | 0.10 |
| 1354 | 15 | 0.11793957590542314 | 0.10 |
| 1354 | 21 | 0.11793957590542314 | 0.10 |
| 1369 | 0 | 0.12432307869570236 | 0.10 |
| 1369 | 2 | 0.10333258778796695 | 0.10 |
| 1369 | 3 | 0.12432307869570236 | 0.10 |
| 1369 | 5 | 0.10120778349362558 | 0.10 |

上述位置的walk与stand字节相同，警告同时适用于两条资源路径；没有因完整原生格式通过而清除。138和1539侧车保留`user approved static exported raster only; native timing, head attachment and in-game composition remain pending`；其批准只针对以前指定四倍PNG／SHA，本批1倍输出的visualAccepted仍为false。

本批不等于全部头饰完成：商品目录35个头饰ID中目前只有20件拥有完整世界候选，其他头饰世界状态仍缺；七层人物、其余服饰、怪物、特效及原生UI的完整缺口另见[整款待办](ART_COMPLETION_BACKLOG_20261116.md)。原时序、挂点、运行、手机显示及用户视觉验收均未通过。
