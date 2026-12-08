# 玄玉机甲的待机与行走

商城 Item4668 装备到外层后，站立显示玄玉机甲，行走显示露出乘员的机括座车。两种外形沿用同一块青玉徽、白金云甲及铜边。候选以原生层深合成关羽，检查四向的驾驶舱开口、外甲遮挡和轮廓。 [佩戴预览](wear-layer-review.png) · [原生逐帧](native-contact.png)

| 原画 | 用途 | 实际参考记录 |
| --- | --- | --- |
| [站立母图](stand-master.png) | 机甲站立正向与背向 | [生图回执](stand-master.png.generation.json) |
| [侧身修订原画](stand-side-master.png) | 收正侧向机甲厚度并用于东西镜像 | [生图回执](stand-side-master.png.generation.json) |
| [座车母图](walk-master.png) | 机括座车行走的独立方向与制动相位 | [生图回执](walk-master.png.generation.json) |

两条 BGRA8 原生资源共 48 个帧位，保留坐标、像素窗及 12 个原生镜像配对。固定档案和已装配副本均通过预检查、试装、逐帧读回、重复安装和逐字节恢复。实机确认穿戴与切换时机仍待完成。 [商城与原生层路由](routing-evidence.json) · [装配清单](stock-overlay/manifest.json) · [已装配副本回执](stock-overlay/exact-6184-fixture-receipt.json)
