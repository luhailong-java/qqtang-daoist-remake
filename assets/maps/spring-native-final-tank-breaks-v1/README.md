# 三件坦克地图道具的原生破坏动画

三段破坏动作共 9 个可见帧和 3 个原生末尾空帧。六张实图逐项核对了 46 处正向摆位。 [原生解码预览](native-contact.png)

| 图元 | 实际原生图与在游戏中的用途 |
| --- | --- |
| 19034 金绳银锥箱 | `object/mapElem/tank/elem34_die.img` · [站姿接续](19034/die-00.png) · [箱角和绳结开裂](19034/die-01.png) · [箱板与银锥分离](19034/die-02.png) |
| 19041 蓝灰石墙 | `object/mapElem/tank/elem41_die.img` · [站姿接续](19041/die-00.png) · [蓝石初裂](19041/die-01.png) · [蓝灰石碎落](19041/die-02.png) |
| 19042 淡紫石墙 | `object/mapElem/tank/elem42_die.img` · [站姿接续](19042/die-00.png) · [紫石开裂](19042/die-01.png) · [紫灰石碎落](19042/die-02.png) |

[六格新绘母版](tank-final-master.png)的两列分别是三件物件的断裂与碎落。创作实际附入[本项目三种原创站姿](standing-reference.png)和[同系列原生尺寸破坏动作](../spring-native-tank-and-ornament-breaks-v1/native-contact.png)。各段首帧取自实际已装的原创站姿；19034 首帧最右一列透明度按原生范围轻微收敛。两种石碎末帧以新画碎片的透明度和邻域强度配准原生面积与淡边。 [母版生成回执](tank-final-master.png.generation.json) · [站姿参考图来源](standing-reference.png.source.json)

原生目录编号 19、破坏动作编号 6 经过固定动作表、图元属性和原地图层验证。三件道具的生命期字段均为 1。逐帧读回保留原尺寸、帧偏移、容器和末空帧，A8/A32 边界偏差至多一像素，可见面积偏差至多 12%。 [逐图原生与地图证据](art-evidence.json)

运行 `python -B assets/maps/spring-native-final-tank-breaks-v1/prepare.py --check --fixture` 可复验隔离安装、重复应用和恢复。正式客户端的实际战斗表现待实机验收。 [隔离安装回执](final-tank-fixture-v1/fixture-receipt.json)
