# 田野图元的爆毁与触发动作

五件已装入的田野物件有独立三帧破坏动作，青玉叶团另外有两帧机关触发。原生导出保留 17 个帧窗、偏移、尺寸与原始帧序。33 张相关地图的放置数据已与固定源逐文件比对。

| 对局用途 | 逐帧实际输出 |
| --- | --- |
| 6003 青玉叶团，爆毁时叶片分开并坠落 | [将裂](6003/die-00.png) · [松开](6003/die-01.png) · [散落](6003/die-02.png) |
| 6003 青玉叶团，被地图机关触发时抬起、落下 | [抬起](6003/trigger-00.png) · [回落](6003/trigger-01.png) |
| 6004 象牙狮纹台，浮雕裂开，石块滑落 | [将裂](6004/die-00.png) · [松开](6004/die-01.png) · [散落](6004/die-02.png) |
| 6005 折纹青玉台，沿台面斜向开裂散开 | [将裂](6005/die-00.png) · [松开](6005/die-01.png) · [散落](6005/die-02.png) |
| 6006 向阳花，花瓣脱开后散成花瓣和绿叶 | [将裂](6006/die-00.png) · [松开](6006/die-01.png) · [散落](6006/die-02.png) |
| 6012 金边鱼骨化石，眼珠与雕刻肋片分开 | [将裂](6012/die-00.png) · [松开](6012/die-01.png) · [散落](6012/die-02.png) |

三张透明原画由内置图像工具生成。[田野物件母版 A](props-a-master.png)与[母版 B](props-b-master.png)两次都实际附入[现有田野造型一览](approved-field-props-contact.png)和[已装入的青玉破坏原画](../spring-native-water-field-props-v1/field-jade/break-master.png)。单独重绘[青玉和向阳花末帧](loose-finals-master.png)时实际附入两张阶段母版和田野造型一览，增加碎片间的空隙。提示词、实际文件路径与散列随母图记录。

[原生像素总览](native-contact.png) · [逐帧透明边界、覆盖量与原生偏移](art-evidence.json) · [实际安装读回](installation-receipt.json)

运行 `python assets/maps/spring-native-field-breaks-v1/prepare.py --check --fixture` 可复算原生编码、隔离安装、重复应用和恢复。实机遮挡、节奏和触发待验收。
