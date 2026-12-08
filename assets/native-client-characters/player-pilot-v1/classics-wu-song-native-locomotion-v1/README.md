# 武松四向站立与行走

武松 Role7 使用 `10701` 的独立发层、面部、衣身、鞋靴和头巾。每层有四向各一帧站立和各六帧行走，共 10 条原生路径及 140 个非空帧位。沿用项目《水浒传》武松母图中的金纹青巾、珠串、红腰绳和虎纹围片。走相分开处理摆动的巾带、衣襟与鞋靴。 [图源、角色路由和帧证据](routing-evidence.json)

每帧保留原生帧窗、偏移、颜色格式、重复分组及对应左右镜像。每个独立图层的 PNG 都来自写回后的解码帧。合成预览采用原生层序，APNG 以 90 毫秒展示逐步位置。共有头、身、脚的叠层露出按帧量化留在路由证据中。 [四向合成](review/native-contact.png) · [向右走](review/right.apng) · [向后走](review/up.apng) · [向左走](review/left.apng) · [向前走](review/down.apng)

固定包和装配包的隔离副本验证了试装、逐帧读回、重复安装和逐字节恢复。实际装备遮挡及比赛中的播放仍待验收。 [固定包夹具](wu-song-role7-stock-v1/fixture-receipt.json) · [装配包夹具](wu-song-role7-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-wu-song-native-locomotion-v1/prepare.py --fixture --check
```
