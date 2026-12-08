# 灵鹤与蝶翼灵龙的四向站走动作

四款灵伴共八条原生资源和 192 个帧位。两款灵鹤有独立的正、背、侧构图，走路时交替抬足和承重，持杖翼羽随身体运动。两款灵龙按原生索引展开和折叠蝶翼，盘尾与翅膀分别运动。逐帧保留灵龙飞行身体与地面影子的原生距离。

| 模型 | 同编号原画与实际用途 | 项目构图参考 | 原生回读 |
| --- | --- | --- | --- |
| 16 翠翼灵龙 | [宝蓝蝶翼、金角和青绿色龙身](../../native-client-ui/extra-icons-v1/painted-cells/class-016.png) | [兰绢蝶翼开合母图](../spring-native-crane-orchid-wings-v1/butterfly-master.png)，参考收翼和张翼比例 | [盘旋](16/stand/contact.png) · [飞行](16/walk/contact.png) |
| 20 金冠灵鹤 | [金冠、金云杖、朱绢和侧面羽毛](../../native-client-ui/extra-icons-v1/painted-cells/class-019.png) | [素翎鹤翼](../spring-native-crane-orchid-wings-v1/crane-master.png)及[青羽云鸭四向步态](../../characters/spring-native-cloud-duck-walk-v1/walk-master.png)，参考层叠翅羽、背面结构、爪趾触地 | [站姿](20/stand/contact.png) · [行走](20/walk/contact.png) |
| 22 碧杖灵鹤 | [碧云杖、粉绢和玉纹头饰](../../native-client-ui/extra-icons-v1/painted-cells/class-020.png) | [素翎鹤翼](../spring-native-crane-orchid-wings-v1/crane-master.png)及[青羽云鸭四向步态](../../characters/spring-native-cloud-duck-walk-v1/walk-master.png)，参考层叠翅羽、背面结构、爪趾触地 | [站姿](22/stand/contact.png) · [行走](22/walk/contact.png) |
| 24 绛翼灵龙 | [紫绛蝶翼、金角和粉色龙身](../../native-client-ui/extra-icons-v1/painted-cells/class-021.png) | [兰绢蝶翼开合母图](../spring-native-crane-orchid-wings-v1/butterfly-master.png)，参考收翼和张翼比例 | [盘旋](24/stand/contact.png) · [飞行](24/walk/contact.png) |

固定包保留 100 × 100 声明画布、四向索引、原生偏移、像素模式、复帧和镜像关系。全部素材经逐帧解码、几何与透明度检查、隔离安装、重复应用和还原验证。实机召唤和地图上的播放节拍待验收。 [美术证据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [交付清单](spring-native-catalog-pets-cranes-and-loongs-v1-loose-transaction/manifest.json) · [隔离试装回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

从仓库根目录使用带 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-cranes-and-loongs-v1/prepare.py --check
```
