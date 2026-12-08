# 珊瑚立石、帆船和翡翠帐篷的原生状态美术

根据三个已有地图图元的原创站姿，绘制同一图元在触发图包中的替换画面。珊瑚立石从底部起浪，经双峰水花回落。帆船以三帧表现风帆和船舷水纹的轻微变化。翡翠帐篷在中间帧向外鼓起，首尾沿用固定源的重复帧关系。每组保留原生画布、帧窗、挂点、编码和帧序。

| 图元 | 原生路径 | 帧数 | 拼图与装配 |
| --- | --- | ---: | --- |
| 5021 珊瑚立石 | `object/mapElem/water/elem21_trigger.img` | 4 | [拼图](5021/native-contact.png) · [离线装配清单](5021/fixed-trigger-overlay-v1/manifest.json) · [夹具回执](5021/fixed-trigger-overlay-v1/fixture-receipt.json) |
| 5034 帆船 | `object/mapElem/water/elem34_trigger.img` | 3 | [拼图](5034/native-contact.png) · [离线装配清单](5034/fixed-trigger-overlay-v1/manifest.json) · [夹具回执](5034/fixed-trigger-overlay-v1/fixture-receipt.json) |
| 19032 翡翠帐篷 | `object/mapElem/tank/elem32_trigger.img` | 3 | [拼图](19032/native-contact.png) · [离线装配清单](19032/fixed-trigger-overlay-v1/manifest.json) · [夹具回执](19032/fixed-trigger-overlay-v1/fixture-receipt.json) |

三个图包从固定源打包后逐帧解码复核，已通过独立夹具的预检、应用、再次应用及还原。地图记录分别有 12、3、7 个放置锚点，帆船还有 4 个有符号占位。地图中的实际触发时机待接入后确认。 [珊瑚逐帧依据](5021/art-evidence.json) · [帆船逐帧依据](5034/art-evidence.json) · [帐篷逐帧依据](19032/art-evidence.json)

三个母图使用内置 ImageGen 与项目原画，帆船母图追加一次透明背景编辑。 [珊瑚母图与生成记录](coral-master.png.generation.json) · [帆船母图与生成记录](ship-master.png.generation.json) · [帐篷母图与生成记录](tent-master.png.generation.json)

## 离线复验

`--standing-base` 指向已经采用下列原创站姿的包数据目录，包含 `object.pkg` 和 `object.idx`。该参数用来只读核对已验收的站姿和待替换的原始触发图。夹具从固定归档使用独立副本验证装配清单与还原。

| 图元 | 所需的原创站姿 SHA-256 |
| --- | --- |
| 5021 | `1ac4aeb1eb20e28afe5a52382dc91e67027e0063dd33670c8b2dd37615362b80` |
| 5034 | `4531b0a11d95005837e630c7f39cd1754afc460d41108ef8dd2af744887b2491` |
| 19032 | `996082c1f581fc89ff34435c8ed31e9422e0edae30a4186d9ca7aa0b387e1c53` |

从仓库根目录运行，将示例路径换成同一套已验收站姿的包数据目录。

```powershell
python -B assets/maps/spring-native-placed-object-trigger-variants-v1/prepare.py --check --fixture --standing-base 'C:/path/to/client-patched/data'
```
