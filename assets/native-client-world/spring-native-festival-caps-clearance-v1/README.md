# 六件春节帽饰的原生四向站走

这批沿用商城登记物品各自的同编号原创原画。两条绢巾的侧面重新定位结绳，北面用自己的背带和绢褶衔接。绣纹帽单独裁出后片。草莓帽的正面抬高开口，北面用同幅草莓原画重排果籽与叶柄。双卷发保留鬓边卷束并补齐后发，珠花额饰朝两边移开长珠串。

| 物品 | 实际原画 | 站立和走动叠放 |
| --- | --- | --- |
| 1146 红绿绢巾 | [红绿绢巾原画](../../native-client-ui/cap-extra-v1/painted-cells/class-025.png) | [四向叠放](1146/native-contact.png) |
| 1147 蓝白绢巾 | [蓝白绢巾原画](../../native-client-ui/cap-extra-v1/painted-cells/class-026.png) | [四向叠放](1147/native-contact.png) |
| 2701 云纹帽 | [云纹绣帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-228.png) | [四向叠放](2701/native-contact.png) |
| 2975 夏日草莓 | [草莓帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-245.png) | [四向叠放](2975/native-contact.png) |
| 4104 魅卷儿 | [双卷发原画](../../native-client-ui/cap-extra-v1/painted-cells/class-296.png) | [四向叠放](4104/native-contact.png) |
| 4342 珠花额饰 | [珠花额饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-331.png) | [四向叠放](4342/native-contact.png) |

12 条原生资源、288 个非空帧位通过隔离预检、安装、逐字节读回、重复应用和还原。原生帧窗、偏移、颜色编码、复帧和镜像保留。林冲、关羽和赵云在 Alpha 32／128 下逐帧保持原有帽发接触，面部覆盖没有增加。2699 后冠仍需对齐，3900 透明玻罩仍需通过遮挡检查，实机换装和站走节拍待验。 [安装清单](festival-caps-clearance-loose-transaction-v1/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-clearance-v1/prepare.py --check --fixture
```
