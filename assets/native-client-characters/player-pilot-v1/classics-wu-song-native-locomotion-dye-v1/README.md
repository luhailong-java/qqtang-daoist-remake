# 武松四向站走的原生染色

Role7 的发层和衣层各有站立与行走的原生染色路径，共 4 条、56 个非空帧。发顶受染，鬓角、发根和后颈保持暖棕。衣层只染青色布面，虎纹、朱色腰绳、珠串、玉饰和滚边依照武松母图保留本色。包内及散文件中均无原生帽、脸、鞋站走染色资源。 [原生记录和图源](routing-evidence.json)

四个衣层行走帧的染色窗与彩色窗有原生差异，按各自偏移映射。原生帧窗、左右镜像、重复组和 RGB565/透明度格式均保留。对照图按原生图层顺序使用自有彩色部件和示例染色，实际选色与装备遮挡待客户端验收。 [原色和示例染色对照](native-contact.png)

固定包和装配包的隔离副本分别通过试装、重装、逐帧读回和逐字节恢复。 [固定包夹具](wu-song-role7-dye-stock-v1/fixture-receipt.json) · [装配包夹具](wu-song-role7-dye-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-wu-song-native-locomotion-dye-v1/prepare.py --fixture --check
```
