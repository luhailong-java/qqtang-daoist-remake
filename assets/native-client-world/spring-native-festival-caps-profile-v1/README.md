# 十四件商城帽饰的侧面与后片

这批使用同编号道具原画。兔耳、绒翎与双髻的后片从本件的绒面和发束裁出，车帽的帽舌在北向藏到远侧。草帽、礼冠与兜帽用原画里的绣边、飘带和毛球保持四向辨识度。

| 物品 | 实际原画 | 原生四向站走 |
| --- | --- | --- |
| 1222 赤金骑盔 | [骑盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-034.png) | [叠放](1222/native-contact.png) |
| 1300 兔耳帽 | [兔耳帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-051.png) | [叠放](1300/native-contact.png) |
| 1301 花卷帽 | [花卷帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-052.png) | [叠放](1301/native-contact.png) |
| 1450 金坠双髻 | [双髻原画](../../native-client-ui/cap-extra-v1/painted-cells/class-059.png) | [叠放](1450/native-contact.png) |
| 1473 翠枝鸟帽 | [鸟帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-065.png) | [叠放](1473/native-contact.png) |
| 1628 红绳草帽 | [草帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-077.png) | [叠放](1628/native-contact.png) |
| 1876 绿叶红结鸭舌帽 | [鸭舌帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-117.png) | [叠放](1876/native-contact.png) |
| 1883 绿花后扣帽 | [后扣帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-124.png) | [叠放](1883/native-contact.png) |
| 1885 细纹礼帽 | [礼帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-126.png) | [叠放](1885/native-contact.png) |
| 1886 青羽货车帽 | [青羽货车帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-127.png) | [叠放](1886/native-contact.png) |
| 1887 粉花货车帽 | [粉花货车帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-128.png) | [叠放](1887/native-contact.png) |
| 2142 墨金面冠 | [面冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-164.png) | [叠放](2142/native-contact.png) |
| 3948 红翎仪冠 | [仪冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-290.png) | [叠放](3948/native-contact.png) |
| 4197 毛绒护目帽 | [护目帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-307.png) | [叠放](4197/native-contact.png) |

28 条原生站走资源、672 个非空帧位。帧窗、偏移、颜色编码、复帧及镜像均与原生登记一致。林冲、关羽和赵云在 4,032 项 Alpha 32／128 叠放检查中保持帽发接触，面部覆盖没有增加。隔离预检、应用、逐字节读回、重复应用及还原通过。1879 的侧面头带贴合和 1884 的耳罩连接需要继续修整。实机换装和步态节拍待走查。 [安装清单](festival-caps-profile-loose-transaction-v1/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-profile-v1/prepare.py --check --fixture
```
