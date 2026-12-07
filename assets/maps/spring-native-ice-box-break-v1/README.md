# 冰面机器人原生破坏动画

冰面机器人 14100 的破坏动画针对八张推箱地图的 50 处已登记摆位。保留原有七个原生窗口和位置，冰面先起裂，碎片向四周弹开后逐步缩小下落。 [七帧解码预览](native-review.png)

| 原生读回图 | 游戏画面 |
| --- | --- |
| [第一帧](14100/die-00.png) | 冰面机器人开裂，三片细碎冰屑从边缘弹起 |
| [第二帧](14100/die-01.png) | 九片大小不一的冰晶向四周散开 |
| [第三帧](14100/die-02.png) | 七片冰晶缩小，深蓝晶棱仍可辨识 |
| [第四帧](14100/die-03.png) | 六片冰晶向下聚落 |
| [第五帧](14100/die-04.png) | 六片晶屑收成扁平弧线 |
| [第六帧](14100/die-05.png) | 五片小晶屑下降 |
| [第七帧](14100/die-06.png) | 四枚微小冰屑留下末态 |

[原创母版](ice-kit-master.png)含开裂本体和三种独立冰片，实际附入[本项目箱件站姿](../spring-native-final-box-breaks-v1/approved-box-stand-contact.png)与[本项目蓝冰碎片母版](../spring-native-rail-and-season-breaks-v1/ice-dispersed-master.png)。最初候选把格纹画进了 Alpha，七张导出帧均使用这张透明的修订母版。 [正式母版生成记录](ice-kit-master.png.generation.json) · [早期候选记录](rejected-atlas-receipt.json)

前相保留站姿的冰面、双眼、钴蓝底座与金角。后六相对原创独立碎片做大小、旋转和落点配准。每张原生解码的 A8/A32 边界和可见面积均与原有帧一致。 [逐帧对位与地图摆位](art-evidence.json) · [原生图](14100/elem100_die.img)

使用 `python -B assets/maps/spring-native-ice-box-break-v1/prepare.py --fixture --check` 复验隔离安装、重复应用与恢复。正式游戏中的对局观感待实机核对。 [隔离试装回执](ice-box-fixture-v1/fixture-receipt.json)
