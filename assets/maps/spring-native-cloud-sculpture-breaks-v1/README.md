# 抢包山云碑和雕塑场景的爆毁状态

四件正生命周期图元共有 13 个原生爆毁帧，覆盖 36 张地图的 1,570 处正编号放置。每条动画沿用已安装的站立版造型和原生帧窗。灰石像首帧沿用与原包一样的站立图衔接。

| 对局用途 | 逐帧原生解码图 |
| --- | --- |
| 8007 抢包山云纹蓝碑，沿金边开裂后散成蓝色断片 | [初裂](8007/die-00.png) · [裂缝扩大](8007/die-01.png) · [崩角](8007/die-02.png) · [分离](8007/die-03.png) |
| 12002 蓝色方形雕座，台面裂成两段，保留云纹底边 | [初裂](12002/die-00.png) · [开裂](12002/die-01.png) · [散落](12002/die-02.png) |
| 12003 绿色方形雕座，内框分开并在底座上小幅错位 | [初裂](12003/die-00.png) · [开裂](12003/die-01.png) · [散落](12003/die-02.png) |
| 12004 灰色圆石像，围边开裂，石盖离开底圈 | [原位](12004/die-00.png) · [崩边](12004/die-01.png) · [错开](12004/die-02.png) |

[云碑母版](cloud-stone-master.png)生成时实传了[云碑原画](../bun/pieces/8007-blue-cloud-stone.png)、[冰棘碎片](../spring-native-popular-breaks-v1/ice-loose-master.png)和[机械爆毁](../spring-native-machine-breaks-v1/machine-blocks-master.png)。[雕塑母版](sculpture-master.png)生成时实传了[蓝雕座](../sculpture/pieces/12002-blue-stone.png)、[绿雕座](../sculpture/pieces/12003-green-stone.png)、[灰石像](../sculpture/pieces/12004-grey-idol.png)和机械爆毁母版。[两张裂片扩开图](open-breaks-master.png)附入上述两张母版与冰棘碎片。原画旁保留实际的提示词、输入散列和生成记录。

[原生解码总览](native-contact.png) · [逐帧透明度和地图放置](art-evidence.json) · [隔离安装清单](cloud-sculpture-fixture-v1/manifest.json) · [夹具读回](cloud-sculpture-fixture-v1/fixture-receipt.json)

在仓库根目录运行 `python -B assets/maps/spring-native-cloud-sculpture-breaks-v1/prepare.py --check --fixture` 可重算原生编码并复核隔离安装、重复应用和精确恢复。`--verify-client-maps <客户端目录>` 核对实际地图布局文件。实机观感待验收。
