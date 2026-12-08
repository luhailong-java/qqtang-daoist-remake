# 四件原创角色头部蒙皮

双髻娃娃、悟空、唐僧和沙僧各从本物品的同编号原创图生成一张三向真透明母图。东向朝屏幕右侧，北向单独画发丝、冠背和束带，南向保留正面表情，西向按原生帧登记镜像。四张母图均使用内置 ImageGen，每一件的提示和收据记录实际上传路径及图像来源。

| 物品 | 实际上传原画 | 新母图和用途 | 提示与生成收据 | 原生叠放 |
| --- | --- | --- | --- | --- |
| 2490 双髻娃娃 | [同编号原画](../../native-client-ui/cap-extra-v1/painted-cells/class-210.png) | [三向蒙皮](2490/master.png)，双髻、红绳与笑脸 | [提示](2490/prompt.txt) · [收据](2490/master.png.generation.json) | [四向站走](2490/native-contact.png) |
| 2974 悟空 | [同编号原画](../../native-client-ui/cap-extra-v1/painted-cells/class-244.png) | [三向蒙皮](2974/master.png)，棕色鬃发和玉纹金箍 | [提示](2974/prompt.txt) · [收据](2974/master.png.generation.json) | [四向站走](2974/native-contact.png) |
| 3036 唐僧 | [同编号原画](../../native-client-ui/cap-extra-v1/painted-cells/class-251.png) | [三向蒙皮](3036/master.png)，三瓣金冠、双垂片和金丝冠背 | [提示](3036/prompt.txt) · [收据](3036/master.png.generation.json) | [四向站走](3036/native-contact.png) |
| 3037 沙僧 | [同编号原画](../../native-client-ui/cap-extra-v1/painted-cells/class-252.png) | [三向蒙皮](3037/master.png)，卷纹冠箍、胡须和玉坠 | [提示](3037/prompt.txt) · [收据](3037/master.png.generation.json) | [四向站走](3037/native-contact.png) |

8 条原生站走资源、192 个非空帧位。原生帧窗、偏移、颜色编码、复帧和镜像均保留。林冲、关羽和赵云通过 1,152 项 Alpha 32／128 的逐帧遮挡和帽发接触检查。隔离预检、应用、逐字节读回、重复应用及还原均通过。实机换装与步态节奏待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-skins-v1/prepare.py --check --fixture
```
