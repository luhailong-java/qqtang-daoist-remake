# 彩羽灵鸡和颅蝠的原生站走动作

三款灵伴共六条站走资源和 144 个原生帧位。四个朝向按照固定档案的右、背、左、前读取。彩羽灵鸡保留原生站姿复帧，行走时交替落足，前后收抬趾尖。两款颅蝠始终悬浮，翅膜绕肩关节开收，背面为各自的头骨和额饰，前后及侧面用同编号原画分别取材。

| 模型 | 同编号原画与用途 | 项目角度参考 | 原生回读 |
| --- | --- | --- | --- |
| 26 彩羽灵鸡 | [红冠、翼羽和正面原画](../../native-client-ui/extra-icons-v1/painted-cells/class-022.png) | [青羽云鸭四向步态](../../characters/spring-native-cloud-duck-walk-v1/walk-master.png)，参考角度、背部轮廓和落足顺序 | [站立](26/stand/contact.png) · [行走](26/walk/contact.png) |
| 77 青纹颅蝠 | [玉额饰、头骨与青色翅膜](../../native-client-ui/extra-icons-v1/painted-cells/class-025.png) | [玄纹夜蝠翼开合图集](../spring-native-night-bat-wings-v1/wing-atlas.png)，参考左右翅尖、肩关节和翼膜折叠 | [盘旋](77/stand/contact.png) · [飞行](77/walk/contact.png) |
| 78 赤眼颅蝠 | [金额饰、赤眼头骨与紫色翅膜](../../native-client-ui/extra-icons-v1/painted-cells/class-026.png) | [玄纹夜蝠翼开合图集](../spring-native-night-bat-wings-v1/wing-atlas.png)，参考左右翅尖、肩关节和翼膜折叠 | [盘旋](78/stand/contact.png) · [飞行](78/walk/contact.png) |

逐帧核对声明画布、方向、偏移、几何边界、透明度、像素模式、复帧和适用原生镜像。三个模型均有固定宠物查找，相关站走路径均来自松散资源。隔离安装、原生回读、重复应用和逐字节还原通过。对局中的召唤、跟随路径与播放节拍待实机验收。 [美术与坐标证据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](spring-native-catalog-pets-articulated-v1-loose-transaction/manifest.json) · [隔离试装](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

从仓库根目录使用带 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-articulated-v1/prepare.py --check
```
