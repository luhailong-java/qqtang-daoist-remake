# 沙漠云纹石和城镇朱砂鼓

沙漠图元 1004 的云纹石覆盖 17 张地图的 521 处摆放。城镇图元 3004 的朱砂鼓覆盖 27 张地图的 645 处摆放。三条原生资源分别保留原有帧窗、带符号偏移、非像素字节及透明面积。 [四张原生解码原比例](native-contact.png) · [逐帧参数和地图使用](render-evidence.json)

| 交付路径 | 用途 |
| --- | --- |
| [1004/stand-00.png](1004/stand-00.png) | 沙漠云纹石，竖向米灰石块和玉青云纹 |
| [3004/stand-00.png](3004/stand-00.png) | 城镇朱砂鼓，保留太极徽和雕玉垫座 |
| [3004/die-00.png](3004/die-00.png) | 鼓皮及鼓身开裂，基座保持连片 |
| [3004/die-01.png](3004/die-01.png) | 鼓皮、鼓身和台座断为数块 |

透明母图使用内置 ImageGen，实传本项目原有云纹石、朱砂鼓及沙漠教程原生爆毁尺寸预览。工具未披露实际型号和画质。四个原生图由相应母图区域配准、缩放和编码产生。 [实际参考绝对路径与用途](master.png.generation.json) · [逐区提示](prompt.txt)

在仓库根运行 `python -B assets/maps/spring-native-town-drum-desert-cloudstone-v1/prepare.py --check --fixture` 复核三条源槽、四张原生解码、重复安装及字节级恢复。 [固定原包隔离回执](town-desert-fixture-overlay-v1/fixture-receipt.json)
