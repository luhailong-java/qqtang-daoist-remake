# 沙僧原生普通衣层动作

Role21 的默认衣层 `12101` 覆盖胜利、败退、落败、待机和触发五条原生路径，共 66 个帧位。原生 109 份编号 INI、2 份 CFG 和固定源包索引均已查验。五条路径均由 Role21 专用。 [路径和配置证据](all-patched-overlay/routing-evidence.json)

| 成图 | 实际输入与用途 |
| --- | --- |
| [胜利母图](win-master.png) · [回执](win-master.png.generation.json) | [沙僧原创主图](../../../characters/classics-masters-v1/sha-seng/master-rgba.png) 用于造型。 [孙尚香结算母图](../classics-sun-shangxiang-native-results-v1/master.png) 用于画风、足底比例和节奏。抬手庆祝两次，红金纸屑升散，末帧重复第 11 帧。[20 帧预览](win-preview.png) |
| [败退母图](die-master.png) · [回执](die-master.png.generation.json) | [沙僧原创主图](../../../characters/classics-masters-v1/sha-seng/master-rgba.png) 用于造型。 [夜翎骨鸮败退母图](../../spring-native-adventure-late-roles81-136-v1/30067-ends.png) 用于淡青轮廓和半透明浮影参考。九幅守留环杖和合手，逐帧保留原生上升偏移和最高 Alpha。[9 帧预览](die-preview.png) |
| [落败母图](lose-master.png) · [回执](lose-master.png.generation.json) | [沙僧原创主图](../../../characters/classics-masters-v1/sha-seng/master-rgba.png) 用于造型。 [孙二娘结算母图](../classics-sun-er-niang-native-results-v1/master.png) 用于哭泣表情和泪流质感。三幅表现垂眼、闭眼流泪和回气。[3 帧预览](lose-preview.png) |
| [待机母图](wait-master.png) · [回执](wait-master.png.generation.json) | [沙僧原创主图](../../../characters/classics-masters-v1/sha-seng/master-rgba.png) 用于造型。 [林冲待机母图](../classics-lin-idle-v1/master-poses.png) 用于站姿微动和笔触。十幅独立姿势表现转眼、呼吸和打哈欠，最后一帧回到开头。[11 帧预览](wait-preview.png) |
| [触发母图](trigger-master.png) · [回执](trigger-master.png.generation.json) | [沙僧原创主图](../../../characters/classics-masters-v1/sha-seng/master-rgba.png) 用于造型。 [林冲护身反应母图](../classics-lin-trigger-v1/master-guard.png) 用于反应幅度与同一镜头。先惊起，交替侧身护胸，随后落地蹲伏，保存四个重复帧位。[23 帧预览](trigger-preview.png) |

每张母图均由内置图像工具基于表内两张原创图制作，实际输入路径、哈希和提示词见各回执。导出保留原生帧窗、偏移、顺序、复帧和非像素字节。隔离样本已通过安装、逐项读回、重复应用和恢复。灰阶伴随资源、独立 `_cry` 路径和实机播放仍待核查。 [装配快照回执](all-patched-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sha-seng-native-actions-v1/prepare.py --scope all --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-sha-seng-native-actions-v1/prepare.py --scope all --check --fixture --base-data $verifiedSnapshotData
```
