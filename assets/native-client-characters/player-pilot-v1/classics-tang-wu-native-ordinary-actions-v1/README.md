# 唐僧和武松的原生待机与触发动作

唐僧 Role6 和武松 Role7 各绑定一条待机、一条触发路径，对应原生默认衣层 `10601` 与 `10701`，共 63 个帧位。两位人物均使用专属路径，复帧、各帧带符号偏移、原生画窗和全部非像素字节已核对。 [固定源包的角色与动作绑定](routing-evidence.json)

| 成图 | 两张实际参考与用途 |
| --- | --- |
| [唐僧待机母图](tang-seng-wait-master.png) | [唐僧原创主图](../../../characters/classics-masters-v1/tang-seng/master-rgba.png) 用于朱金宝冠、袈裟和经书。 [沙僧待机母图](../classics-sha-seng-native-actions-v1/wait-master.png) 用于笔触、镜头和站姿幅度。五幅原图覆盖 10 帧的闭眼、睁眼和持经微动。 [生成回执](tang-seng-wait-master.png.generation.json) · [原生预览](tang-seng-wait-preview.png) |
| [唐僧触发母图](tang-seng-trigger-master.png) | [唐僧原创主图](../../../characters/classics-masters-v1/tang-seng/master-rgba.png) 用于造型。 [沙僧触发母图](../classics-sha-seng-native-actions-v1/trigger-master.png) 用于紧凑的惊起、护持与落地。12 幅原图覆盖 23 帧的合书收身、离地和蹲伏。 [生成回执](tang-seng-trigger-master.png.generation.json) · [原生预览](tang-seng-trigger-preview.png) |
| [武松待机母图](wu-song-wait-master.png) | [武松原创主图](../../../characters/classics-masters-v1/wu-song/master-rgba.png) 用于靛蓝束发、珠串、虎纹围襟和双刀。 [沙僧待机母图](../classics-sha-seng-native-actions-v1/wait-master.png) 用于原地转眼和站姿的动作幅度。七幅原图用于侧看、眨眼、持鞘和回正。 [生成回执](wu-song-wait-master.png.generation.json) · [原生预览](wu-song-wait-preview.png) |
| [武松触发母图](wu-song-trigger-master.png) | [武松原创主图](../../../characters/classics-masters-v1/wu-song/master-rgba.png) 用于造型。 [沙僧触发母图](../classics-sha-seng-native-actions-v1/trigger-master.png) 用于护胸姿势、惊起和回落的画法。13 幅原图覆盖原生 23 帧，保留双鞘并表现换重心和落地深蹲。 [生成回执](wu-song-trigger-master.png.generation.json) · [原生预览](wu-song-trigger-preview.png) |

母图均由内置图像工具基于表内两张原创图制作。按统一站位等比适配画窗，受冠饰、头巾和着地脚位置影响的帧横向偏离画窗中心至多 3 像素，具体调整记录在清单。固定源包和已装配快照的隔离试装均通过应用、解包读回、重装和还原。灰阶伴随版本及实机触发、播放与画面仍待验收。 [固定源包试装](stock-overlay/fixture-receipt.json) · [已装配快照试装](patched-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-tang-wu-native-ordinary-actions-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-tang-wu-native-ordinary-actions-v1/prepare.py --check --fixture --base-data $verifiedSnapshotData
```
