# 张飞原生待机与机关触发

张飞在 `player16.ini` 对应角色 16。两条彩色原生动作只有该角色消费。沿用角色已落地的玉甲、赤带和浓须，待机以沉肩、呼吸和收拳过渡，触发动作为踏稳、推出双掌、顺势回身。

| 图或序列 | 实际用途 |
| --- | --- |
| [idle-master.png](idle-master.png) | 六张原创待机关键姿母版，选取五张接入实际帧位 |
| [trigger-master.png](trigger-master.png) | 十一张原创机关触发关键姿，棋盘格留空位不使用 |
| [wait/frame-00.png](wait/frame-00.png) 至 `wait/frame-07.png` | 待机八个实际原生帧，绑定 `object/cloth/cloth11601_wait.img` |
| [trigger/frame-00.png](trigger/frame-00.png) 至 `trigger/frame-22.png` | 机关触发二十三个实际原生帧，绑定 `object/cloth/cloth11601_trigger.img` |
| [idle-native-contact.png](idle-native-contact.png) | 待机原生解码序列和脚底基线检查 |
| [trigger-native-contact.png](trigger-native-contact.png) | 触发原生解码序列和脚底基线检查 |

两张母版分别调用内置图像工具，两次均实际附入项目张飞角色母版和已安装的胜利动作母版。工具回执保留实际输入、哈希与提示词，实际模型和画质字段未披露。原生导出沿用源帧尺寸、偏移、透明像素规范和顺序。 [张飞角色母版](../../../characters/classics-masters-v1/zhang-fei/master-rgba.png) · [张飞胜利动作母版](../classics-zhang-fei-victory-v1/master.png) · [源帧位置](source-geometry.json) · [逐帧清单](manifest.json)

`python -B assets/native-client-characters/player-pilot-v1/classics-zhang-fei-idle-trigger-v1/check-delivery.py` 可复验交付帧和安装清单。具有固定源包时，`prepare.py --check --fixture` 可重放原生注册与隔离安装。两条 `_m` 灰度路径仍需确认消费入口，动作效果待实际客户端验收。 [安装回执](installation-receipt.json)
