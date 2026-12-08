# 六件原创头部与兽面装饰

内置 ImageGen 分别使用六件同编号原画，并实际上传 [1140 的透明三视母图](../spring-native-festival-caps-hair-skins-v1/1140/master.png) 作为列宽和透明留白参考。每张母图独立绘制东、北、南三向，西向按原生镜像。白狐与橘猫沿原生帽饰高度佩戴，保留原有脸部下缘。八戒的长耳按两幅之间的透明间隔选取画窗。

| 物品 | 实际上传原画 | 新母图和用途 | 提示与生成收据 | 原生叠放 |
| --- | --- | --- | --- | --- |
| 2256 白狐面饰 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-174.png) | [三向母图](2256/master.png)，白狐面、薄荷色发束和金铃穗 | [提示](2256/prompt.txt) · [收据](2256/master.png.generation.json) | [四向站走](2256/native-contact.png) |
| 2336 赤焰花冠头部 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-183.png) | [三向母图](2336/master.png)，火红发束和珠花 | [提示](2336/prompt.txt) · [收据](2336/master.png.generation.json) | [四向站走](2336/native-contact.png) |
| 2892 红绢少年头部 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-241.png) | [三向母图](2892/master.png)，栗色侧发、红绢及玉扣 | [提示](2892/prompt.txt) · [收据](2892/master.png.generation.json) | [四向站走](2892/native-contact.png) |
| 3038 八戒头部 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-253.png) | [三向母图](3038/master.png)，卷金冠箍、软耳和短吻 | [提示](3038/prompt.txt) · [收据](3038/master.png.generation.json) | [四向站走](3038/native-contact.png) |
| 3613 橘猫面饰 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-257.png) | [三向母图](3613/master.png)，橘纹、金坠与胡须 | [提示](3613/prompt.txt) · [收据](3613/master.png.generation.json) | [四向站走](3613/native-contact.png) |
| 3986 熊猫绒头 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-292.png) | [三向母图](3986/master.png)，黑白绒面、金花和绿结 | [提示](3986/prompt.txt) · [收据](3986/master.png.generation.json) | [四向站走](3986/native-contact.png) |

12 条原生站走资源、288 个非空帧位。原生帧窗、偏移、颜色编码、复帧和镜像保留。林冲、关羽和赵云通过 1,728 项 Alpha 32／128 的遮挡和帽发接触检查。隔离预检、安装、逐字节读回、重复应用及还原均通过。实机换装和步态节奏待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-mascot-skins-v1/prepare.py --check --fixture
```
