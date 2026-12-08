# 四件原创发型蒙皮

栗色短发、蜜金侧卷、梅花墨镜和深栗绒卷各用同编号原画作为内置 ImageGen 的实际参考。新母图从左到右依次是东向、北向和南向，西向沿用原生镜像。1142 与 1143 同时上传了 1140 的透明三视母图作为留白和列宽参考。

| 物品 | 实际上传原画 | 新母图和用途 | 提示与生成收据 | 原生叠放 |
| --- | --- | --- | --- | --- |
| 1140 栗色短发 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-021.png) | [三向蒙皮](1140/master.png)，短簇发与自然微笑 | [提示](1140/prompt.txt) · [收据](1140/master.png.generation.json) | [四向站走](1140/native-contact.png) |
| 1142 蜜金侧卷 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-022.png) · [版式参考](1140/master.png) | [三向蒙皮](1142/master.png)，金发浪卷和后脑发流 | [提示](1142/prompt.txt) · [收据](1142/master.png.generation.json) | [四向站走](1142/native-contact.png) |
| 1143 梅花墨镜 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-023.png) · [版式参考](1140/master.png) | [三向蒙皮](1143/master.png)，梅金镜铰、侧镜腿和笑脸 | [提示](1143/prompt.txt) · [收据](1143/master.png.generation.json) | [四向站走](1143/native-contact.png) |
| 1145 深栗绒卷 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-024.png) | [三向蒙皮](1145/master.png)，短卷刘海与露齿笑 | [提示](1145/prompt.txt) · [收据](1145/master.png.generation.json) | [四向站走](1145/native-contact.png) |

8 条原生站走资源、192 个非空帧位。原生帧窗、偏移、颜色编码、复帧及镜像保留。林冲、关羽和赵云通过 1,152 项逐帧 Alpha 32／128 的脸部遮挡和帽发接触检查。隔离预检、安装、读回、重复应用和逐字节还原通过。实机换装及步态仍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-hair-skins-v1/prepare.py --check --fixture
```
