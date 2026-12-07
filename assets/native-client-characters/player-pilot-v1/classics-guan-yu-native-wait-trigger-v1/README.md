# 关羽原生待机与机关触发

Role1 的 `cloth10101_wait.img` 保留 11 个原生位置，`cloth10101_trigger.img` 保留 23 个位置。待机持青龙刀，依次有沉肩、眨眼、抬手和回稳。触发保持原生紧身戒备、蓄势、腾起与落地的动作外形。两条动画延续原始复帧关系、窗口及偏移。 [待机逐帧](wait-native-contact.png) · [机关触发逐帧](trigger-native-contact.png) · [角色和衣层路由](routing-evidence.json)

| 原画 | 装入用途 |
| --- | --- |
| [待机八格原画](wait-master.png) | 持刀、呼吸、眨眼、抬手至冠边及回稳。 [实际输入和回执](wait-master.png.generation.json) |
| [触发十一格原画](trigger-master.png) | 戒备、屈膝、抬肩、腾空、落地及收势。 [实际输入和回执](trigger-master.png.generation.json) |

两张原画均实际传入关羽项目母图、对应张飞原创动作图与关羽胜利图。解码帧 A8 和 A32 的可见边界与原位差至多一像素，面积差至多 12%。固定原包的隔离测试验证试装、解包读回、重新装配及逐字节还原。实机触发、节拍和灰阶动作待验。 [装配清单](stock-overlay/manifest.json) · [隔离试装回执](stock-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-wait-trigger-v1/prepare.py --check --fixture
```
