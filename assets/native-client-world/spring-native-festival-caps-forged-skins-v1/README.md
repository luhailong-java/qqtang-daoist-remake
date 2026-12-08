# 六件原创节庆冠盔的四向站走

六件各用同编号原画生成独立的东、北、南向母图，并实际上传 [1140 三视母图](../spring-native-festival-caps-hair-skins-v1/1140/master.png) 核对透明留白与列宽。北向单独绘制冠背、侧护件和锁扣，南向呈现原画的纹饰，西向沿用原生镜像。

| 物品 | 实际上传原画 | 新母图和用途 | 提示与生成收据 | 原生叠放 |
| --- | --- | --- | --- | --- |
| 438 金花瓷面 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-013.png) | [三向母图](438/master.png)，金花、釉面和垂穗 | [提示](438/prompt.txt) · [收据](438/master.png.generation.json) | [四向站走](438/native-contact.png) |
| 2344 金玉卷云盔 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-188.png) | [三向母图](2344/master.png)，卷云护耳和合拢金盔 | [提示](2344/prompt.txt) · [收据](2344/master.png.generation.json) | [四向站走](2344/native-contact.png) |
| 2881 金狮额冠 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-233.png) | [三向母图](2881/master.png)，玉纹、狮面和金穗 | [提示](2881/prompt.txt) · [收据](2881/master.png.generation.json) | [四向站走](2881/native-contact.png) |
| 2980 赤漆傩面 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-249.png) | [三向母图](2980/master.png)，黄铜双角、赤漆与青玉 | [提示](2980/prompt.txt) · [收据](2980/master.png.generation.json) | [四向站走](2980/native-contact.png) |
| 4183 赤焰头盔 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-317.png) | [三向母图](4183/master.png)，红釉、金月纹和分片后壳 | [提示](4183/prompt.txt) · [收据](4183/master.png.generation.json) | [四向站走](4183/native-contact.png) |
| 4242 玄冰头盔 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-319.png) | [三向母图](4242/master.png)，冰蓝珐琅、红扣与金纹 | [提示](4242/prompt.txt) · [收据](4242/master.png.generation.json) | [四向站走](4242/native-contact.png) |

12 条原生站走资源、288 个非空帧位。帧窗、偏移、颜色编码、复帧及镜像保留。林冲、关羽和赵云通过 1,728 项 Alpha 32／128 的遮挡和帽发接触检查。隔离预检、应用、逐字节读回、重复应用和还原通过。实机换装与步态待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-forged-skins-v1/prepare.py --check --fixture
```
