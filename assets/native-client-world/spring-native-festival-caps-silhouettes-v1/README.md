# 十五件绢冠与绒帽的四向站走

绢冠、缀珠发饰和官帽保留各自的绣纹及垂饰。绒帽按各自的耳朵、角、绳结和帽发挂点补齐侧向与后片。蓝兔帽重开了朝南的絮面，露出角色眼睛。所有方向沿用同编号原创画稿。

| 物品 | 实际原画 | 原生四向站走 |
| --- | --- | --- |
| 2600 红绢冠 | [绢冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-214.png) | [叠放](2600/native-contact.png) |
| 2601 弯角骨冠 | [骨冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-215.png) | [叠放](2601/native-contact.png) |
| 2608 垂珠发饰 | [发饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-216.png) | [叠放](2608/native-contact.png) |
| 2707 滑雪绒帽 | [绒帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-229.png) | [叠放](2707/native-contact.png) |
| 2710 粉猪绒帽 | [绒帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-231.png) | [叠放](2710/native-contact.png) |
| 2937 包子辫 | [包子辫原画](../../native-client-ui/cap-extra-v1/painted-cells/class-358.png) | [叠放](2937/native-contact.png) |
| 3034 铜铃白兔帽 | [白兔帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-359.png) | [叠放](3034/native-contact.png) |
| 3610 符箓官帽 | [官帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-255.png) | [叠放](3610/native-contact.png) |
| 3623 蓝珠头巾 | [头巾原画](../../native-client-ui/cap-extra-v1/painted-cells/class-265.png) | [叠放](3623/native-contact.png) |
| 3632 花结小猪帽 | [小猪帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-362.png) | [叠放](3632/native-contact.png) |
| 3633 绿结小猪帽 | [小猪帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-363.png) | [叠放](3633/native-contact.png) |
| 3872 绵羊弯弯角 | [羊角帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-275.png) | [叠放](3872/native-contact.png) |
| 4124 小蜜蜂头饰 | [蜜蜂头饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-298.png) | [叠放](4124/native-contact.png) |
| 4257 铜铃麋鹿帽 | [麋鹿帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-325.png) | [叠放](4257/native-contact.png) |
| 4347 蓝兔帽 | [蓝兔帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-336.png) | [叠放](4347/native-contact.png) |

30 条原生站走资源、720 个非空帧位。原生帧窗、偏移、颜色编码、复帧及镜像保留。林冲、关羽和赵云共核对 4,320 项 Alpha 32／128 叠放，保留帽发接触，面部覆盖没有增加。隔离预检、应用、逐字节读回、重复应用和还原通过。实机换装与节拍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-silhouettes-v1/prepare.py --check --fixture
```
