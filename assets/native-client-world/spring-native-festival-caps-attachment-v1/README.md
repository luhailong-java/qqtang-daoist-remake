# 春节帽饰的原生佩戴与站走

绢带侧面沿额头延伸到发结，耳机的近侧耳罩与头梁连接。盔甲、绒角和瑞兽头饰转身时露出专门补绘的后片。珠冠有共用原生画窗的朝向，按登记保留整枚胸花式额纹与共用帧。所有素材沿用各自物品的同编号原画。

| 物品 | 实际原画 | 原生四向站走 |
| --- | --- | --- |
| 1879 三色绢带 | [绢带原画](../../native-client-ui/cap-extra-v1/painted-cells/class-120.png) | [叠放](1879/native-contact.png) |
| 1884 花纹耳机 | [耳机原画](../../native-client-ui/cap-extra-v1/painted-cells/class-125.png) | [叠放](1884/native-contact.png) |
| 1529 云纹面盔 | [面盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-069.png) | [叠放](1529/native-contact.png) |
| 1627 近卫铜盔 | [铜盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-088.png) | [叠放](1627/native-contact.png) |
| 1630 猫耳风镜帽 | [风镜帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-079.png) | [叠放](1630/native-contact.png) |
| 1721 盘角羊帽 | [盘角羊帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-097.png) | [叠放](1721/native-contact.png) |
| 1722 金角牛帽 | [金角牛帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-098.png) | [叠放](1722/native-contact.png) |
| 1725 青玉羊帽 | [青玉羊帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-101.png) | [叠放](1725/native-contact.png) |
| 1833 水玉珠冠 | [水玉珠冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-111.png) | [叠放](1833/native-contact.png) |
| 1834 青玉珠冠 | [青玉珠冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-112.png) | [叠放](1834/native-contact.png) |
| 2122 白虎头饰 | [白虎头饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-149.png) | [叠放](2122/native-contact.png) |
| 2123 青龙头饰 | [青龙头饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-150.png) | [叠放](2123/native-contact.png) |
| 2345 小白云 | [小白云原画](../../native-client-ui/cap-extra-v1/painted-cells/class-189.png) | [叠放](2345/native-contact.png) |
| 2652 晴花头饰 | [晴花头饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-218.png) | [叠放](2652/native-contact.png) |

本批 28 条原生站走资源、672 个非空帧位。帧窗、偏移、颜色编码、复帧及镜像与原生登记一致。在林冲、关羽和赵云的 4,032 项 Alpha 32／128 叠放检查中，面部覆盖没有增加，原有帽发接触保留。隔离预检、应用、逐字节读回、重复应用及还原均通过。实机换装和步态节拍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-attachment-v1/prepare.py --check --fixture
```
