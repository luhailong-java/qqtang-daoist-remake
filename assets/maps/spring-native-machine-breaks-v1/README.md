# 机械地图图元的爆毁动作

四条正生命周期图元在 17 张留存地图中有放置。首次受损时从原地开裂，青玉十字矿车则翻出碎片。全批保留 12 个原生帧窗、各帧偏移和原有尺寸。13008、13009 和 13010 的第一帧均沿用已装入的原生站立结果，延续原包的站立与爆毁首帧同图行为。

| 对局用途 | 原生解码图 |
| --- | --- |
| 13008 三瓣金盖，盖板沿扇纹裂开并掀落角片 | [原位](13008/die-00.png) · [初裂](13008/die-01.png) · [崩角](13008/die-02.png) |
| 13009 青铜按钮台，筒钮与前壳保持可辨，盖板裂成两片 | [原位](13009/die-00.png) · [初裂](13009/die-01.png) · [裂缝扩大](13009/die-02.png) · [双片分离](13009/die-03.png) |
| 13010 象牙孔板，薄裂扩成贯穿盖板的断纹 | [原位](13010/die-00.png) · [初裂](13010/die-01.png) · [断裂](13010/die-02.png) |
| 13067 玉十字矿车，嵌件弹出，车身断为带有铜角和轮子的残片 | [弹出](13067/die-00.png) · [散落](13067/die-01.png) |

[机械盖板母版](machine-blocks-master.png)实际附入[三瓣金盖](../machine/pieces/13008-machine-v1.png)、[青铜按钮台](../machine/pieces/13009-machine-v1.png)与[象牙孔板](../machine/pieces/13010-machine-v1.png)。[矿车母版](jade-cart-master.png)实际附入[矿车站立原画](../machine/pieces/13067-jade-cross-fitting.png)和[田野破坏尾帧原画](../spring-native-field-breaks-v1/loose-finals-master.png)。每张母图旁有图像调用、提示词与参考图散列。内置入口没有披露本次实际型号和画质。

[原生解码总览](native-contact.png) · [逐帧尺寸、透明度和地图放置](art-evidence.json) · [隔离安装清单](machine-break-fixture-v1/manifest.json) · [夹具读回](machine-break-fixture-v1/fixture-receipt.json) · [实际安装读回](installation-receipt.json)

在仓库根目录运行 `python -B assets/maps/spring-native-machine-breaks-v1/prepare.py --check --fixture` 可复算原生编码、安装、重复应用和精确恢复。加 `--verify-client-maps <客户端目录>` 可核实实际地图文件与固定源的字节一致。实机触发与观感待验收。
