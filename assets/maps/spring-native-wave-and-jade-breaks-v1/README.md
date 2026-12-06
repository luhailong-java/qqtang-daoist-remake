# 水墙与玉雕的破坏动作

原生水域和练习地图上的两条破坏路径逐字节同源，分别绑定同一套原创水浪四帧。寻宝卷云台和雕塑地图的左右玉台保留各自的破坏位置、帧数、大小与原生偏移。

| 图元 | 逐帧成图与原生用途 |
| --- | --- |
| 水域 5017 | [起浪](5017/die-00.png) · [浪峰下落](5017/die-01.png) · [浪峰裂开](5017/die-02.png) · [余浪](5017/die-03.png) |
| 练习 15017 | [起浪](15017/die-00.png) · [浪峰下落](15017/die-01.png) · [浪峰裂开](15017/die-02.png) · [余浪](15017/die-03.png) |
| 寻宝 10007 | [台面将裂](10007/die-00.png) · [卷云开裂](10007/die-01.png) · [石块分离](10007/die-02.png) · [碎屑散落](10007/die-03.png) |
| 雕塑 12020 | [浅裂](12020/die-00.png) · [裂纹扩大](12020/die-01.png) · [台面碎裂](12020/die-02.png) |
| 雕塑 12021 | [浅裂](12021/die-00.png) · [裂纹扩大](12021/die-01.png) · [台面碎裂](12021/die-02.png)，对应反向玉雕纹路 |

内置图像工具生成的[透明母版](break-master.png)实际附入[已上线的物件原画](approved-stand-contact.png)与[田野离散碎片画稿](../spring-native-field-breaks-v1/loose-finals-master.png)，生成来源和实际参数见[回执](break-master.png.generation.json)。对卷云台的末帧单独校正碎屑透明覆盖，玉雕的右向图经原生窗拟合后镜像。实际地图文件已核对 53 张。 [原生解码总览](native-contact.png) · [每帧透明轮廓与地图用途](art-evidence.json) · [安装读回](installation-receipt.json)

`python assets/maps/spring-native-wave-and-jade-breaks-v1/prepare.py --check --fixture` 可复算全部 18 个原生帧、隔离安装、重复应用与恢复。
