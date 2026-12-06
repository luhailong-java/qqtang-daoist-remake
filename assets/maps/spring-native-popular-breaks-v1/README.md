# 赛场石座、矿石和冰棘牌的原生破坏状态

五件正生命周期道具补齐 16 个原生破坏帧，覆盖 58 张地图和 3,993 处正编号放置。每件延续已安装的站立版造型。冰棘牌原包的站立与破坏首帧同图，首帧继续复用已安装的站立像素。

| 对局用途 | 逐帧原生解码图 |
| --- | --- |
| 11002 赛场暖砂武字石座，石背开裂，刻字的两片断碑分开 | [将裂](11002/die-00.png) · [断面显露](11002/die-01.png) · [散开](11002/die-02.png) |
| 11003 赛场青灰石座，围金与玉底保持辨识，牌面斜裂 | [初裂](11003/die-00.png) · [崩落](11003/die-01.png) · [两片倾倒](11003/die-02.png) |
| 4004 浅色金矿石，琥珀色矿脉裂开，碎块落向岩底 | [将裂](4004/die-00.png) · [崩角](4004/die-01.png) · [散开](4004/die-02.png) |
| 4012 云纹金矿石，金块沿矿缝松脱，岩体分开 | [将裂](4012/die-00.png) · [矿脉断裂](4012/die-01.png) · [碎块松脱](4012/die-02.png) · [散开](4012/die-03.png) |
| 17103 冰棘牌，冰晶从边缘离台，蓝色底座保持落点 | [原位](17103/die-00.png) · [冰晶崩裂](17103/die-01.png) · [双片分离](17103/die-02.png) |

[赛场石座母版](arena-stones-master.png)沿用两件[暖砂](../match/pieces/11002-martial-stone-sand.png)与[青灰](../match/pieces/11003-martial-stone-grey.png)原画，并实际附入[机械裂片](../spring-native-machine-breaks-v1/machine-blocks-master.png)。[金矿母版](ore-blocks-master.png)实际附入两种[浅色金矿石](../mine/pieces/4004-mine-v1.png)、[云纹金矿石](../mine/pieces/4012-mine-v1.png)与[田野破坏](../spring-native-field-breaks-v1/props-a-master.png)。[冰棘母版](ice-slab-master.png)实际附入[冰棘牌](../common/pieces/17103-ice-thorn-slab.png)与田野破坏母版。[浅色矿石中末帧](ore-loose-master.png)和[冰棘末帧](ice-loose-master.png)分别重画留大碎片间隙。母版旁记录实际提示词、输入散列与宿主证据。

[原生解码总览](native-contact.png) · [透明度、帧偏移和地图放置](art-evidence.json) · [隔离安装清单](popular-break-fixture-v1/manifest.json) · [夹具读回](popular-break-fixture-v1/fixture-receipt.json)

在仓库根目录运行 `python -B assets/maps/spring-native-popular-breaks-v1/prepare.py --check --fixture` 可复算原生编码、安装、重复应用和精确恢复。加 `--verify-client-maps <客户端目录>` 可逐张核对实际地图文件。实机触发与观感待验收。
