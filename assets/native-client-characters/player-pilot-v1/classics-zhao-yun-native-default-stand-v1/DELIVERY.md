# 赵云原生站姿

固定包的 109 份 `Player*.ini` 中，角色 4 独占五个 10401 站姿槽。项目角色表把该角色分配给赵云。导出按原生右、背、左、前顺序。每张 PNG 是替换包经 A5/RGB565 实际解包后的像素，坐标、框尺寸、A8/A32 可见像素与每个方向的母图裁片记录在 [render-evidence.json](render-evidence.json)。

| 画稿 | 用途 |
| --- | --- |
| [head-layers-master.png](head-layers-master.png) · [生图回执](head-layers-master.png.generation.json) | 开面银盔与白羽、四向黑发、干净无须的脸部 |
| [armor-layers-master.png](armor-layers-master.png) · [生图回执](armor-layers-master.png.generation.json) | 银金肩甲、朱红腰带、背披和金边短靴 |
| [native-contact.png](native-contact.png) | 原生帧拼合与分件对照 |

两次内置生图均实际传入项目自有 [赵云四向原画](../../../characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png) 与 [身份立绘](../../../characters/classics-masters-v1/zhao-yun/master-rgba.png)。回执记录工具、提示词和图像哈希。内置工具未回传实际的模型或质量值。

| 原生资源与用途 | 右 | 背 | 左 | 前 |
| --- | --- | --- | --- | --- |
| [cap10401_stand.img](stand/cap10401_stand.img) · 外盔、白羽与侧护 | [right](stand/cap/right.png) | [up](stand/cap/up.png) | [left](stand/cap/left.png) | [down](stand/cap/down.png) |
| [hair10401_stand.img](stand/hair10401_stand.img) · 露发、鬓角与后脑 | [right](stand/hair/right.png) | [up](stand/hair/up.png) | [left](stand/hair/left.png) | [down](stand/hair/down.png) |
| [face10401_stand.img](stand/face10401_stand.img) · 三向目光、背面肤色垫层 | [right](stand/face/right.png) | [up](stand/face/up.png) | [left](stand/face/left.png) | [down](stand/face/down.png) |
| [cloth10401_stand.img](stand/cloth10401_stand.img) · 肩甲、胸甲、披风、扎带 | [right](stand/cloth/right.png) | [up](stand/cloth/up.png) | [left](stand/cloth/left.png) | [down](stand/cloth/down.png) |
| [leg10401_stand.img](stand/leg10401_stand.img) · 短靴与裤口 | [right](stand/leg/right.png) | [up](stand/leg/up.png) | [left](stand/leg/left.png) | [down](stand/leg/down.png) |

`python assets/native-client-characters/player-pilot-v1/classics-zhao-yun-native-default-stand-v1/prepare.py --fixture --check` 复验五个固定包覆盖项、20 个方向位置、每个原生保留字节、挂点、像素模式、透明窗和输出哈希。接入范围和当前验收证据见 [隔离清单](zhao-role4-stand-fixture-v1/manifest.json) 与 [读回回执](zhao-role4-stand-fixture-v1/fixture-receipt.json)。
