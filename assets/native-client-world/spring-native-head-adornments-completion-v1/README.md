# 春节头饰原生站走

以下原画用于角色在地图中的头饰层。每张图的 `master.png.generation.json` 记载实际传入的两张项目参考图与哈希，`native-contact.png` 展示生成帧装到关羽身上的四向效果与前景单帧。

| 原画 | 用途 | 原生资源 |
| --- | --- | --- |
| [2001](2001/master.png) | 缘火，焰心呼吸与偏转 | `thadorn66_stand` 和 `thadorn66_walk` |
| [2045](2045/master.png) | 青瓷福水盆，水平旋转与水花 | `thadorn67_stand` 和 `thadorn67_walk` |
| [2358](2358/master.png) | 墨玉飞弹符，金环和玉封的透视变化 | `thadorn70_stand` 和 `thadorn70_walk` |
| [2708](2708/master.png) | 玉羽灵鹰，四向展翅 | `thadorn95_stand` 和 `thadorn95_walk` |
| [2886](2886/master.png) | 紫晶心冕，金羽随转向展开 | `thadorn94_stand` 和 `thadorn94_walk` |
| [3636](3636/master.png) | 双雏，探头、相依与轻跳 | `thadorn87_stand` 和 `thadorn87_walk` |
| [3776](3776/master.png) | 玉力杠铃，端盘及轴体的四向投影 | `thadorn88_stand` 和 `thadorn88_walk` |
| [4134](4134/master.png) | 莲叶伞，叶面倾转和长茎摆动 | `thadorn74_stand` 和 `thadorn74_walk` |
| [4556](4556/master.png) | 金天环，环轨与星点脉动 | `thadorn97_stand` 和 `thadorn97_walk` |

[安装清单](loose-overlay/manifest.json) 有 18 个原生路径，每条 24 位。保留原有像素模式、原点、方向排布、重复帧和镜像配对。关羽和赵云的装配对比按 32、128 两档 alpha 检查，头饰对面部的遮盖面积不超过固定原版对应帧。[安装与恢复回执](loose-overlay/fixture-receipt.json) 记录在隔离副本中的预检查、安装、重复执行与恢复。土布伞 4499 已在另一批次装入客户端，本批使用该批次的原生结果。
