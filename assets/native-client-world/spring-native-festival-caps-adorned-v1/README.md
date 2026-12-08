# 十四件春节装饰帽的侧向与后片

飞行帽把单侧镜片接到护耳。羽盔保留宝石中脊，羽片转向后壳。动物绒帽、月饼帽和礼帽按自己的原画保留轮廓与饰件，并为背面单独补上绒布、鳞片或金属。所有选图按在售物品编号与原生站走路径绑定。

| 物品 | 实际原画 | 原生四向站走 |
| --- | --- | --- |
| 2481 老式飞行帽 | [飞行帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-203.png) | [叠放](2481/native-contact.png) |
| 2882 绒鸭帽 | [绒鸭帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-234.png) | [叠放](2882/native-contact.png) |
| 2884 花叶菌冠 | [菌冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-236.png) | [叠放](2884/native-contact.png) |
| 2885 仙人掌帽 | [仙人掌帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-237.png) | [叠放](2885/native-contact.png) |
| 3630 大碗菜包子头 | [包子帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-360.png) | [叠放](3630/native-contact.png) |
| 3859 月饼帽 | [月饼帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-279.png) | [叠放](3859/native-contact.png) |
| 3914 紫绸礼帽 | [礼帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-280.png) | [叠放](3914/native-contact.png) |
| 3949 绿蛙绒帽 | [绿蛙帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-291.png) | [叠放](3949/native-contact.png) |
| 4103 王纹虎帽 | [虎帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-295.png) | [叠放](4103/native-contact.png) |
| 4184 金羽盔 | [金羽盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-318.png) | [叠放](4184/native-contact.png) |
| 4245 银羽盔 | [银羽盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-320.png) | [叠放](4245/native-contact.png) |
| 4281 青叶鸭帽 | [鸭帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-324.png) | [叠放](4281/native-contact.png) |
| 4346 三眼鱼帽 | [三眼鱼帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-335.png) | [叠放](4346/native-contact.png) |
| 4420 鱼宝宝绒帽 | [鱼宝宝原画](../../native-client-ui/cap-extra-v1/painted-cells/class-349.png) | [叠放](4420/native-contact.png) |

28 条原生站走资源、672 个非空帧位。帧窗、偏移、颜色编码、复帧和镜像均按原生登记保留，林冲、关羽和赵云通过 4,032 项 Alpha 32／128 脸发叠放检查。隔离预检、安装、逐字节读回、重复应用与还原均通过。实机换装和步态节拍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-adorned-v1/prepare.py --check --fixture
```
