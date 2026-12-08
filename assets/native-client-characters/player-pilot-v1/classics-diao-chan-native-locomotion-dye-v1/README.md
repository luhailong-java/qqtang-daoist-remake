# 貂蝉四向站走的原生染色

Role2 的帽、衣和鞋三层各有站立和行走染色资源，共 6 条原生路径，84 个非空帧。染色取自已装的彩色素材，覆盖两侧垂带、织锦和鞋面。金冠、中央珠玉、嵌件和肤色沿用本色。固定和当前客户端的资源表都只登记了两条彩色发层，`hair10201_stand_m.img` 和 `hair10201_walk_m.img` 在封包和散文件均缺席。[挂接、图源和材质记录](routing-evidence.json)

输出沿用 RGB565、四向帧窗、原生偏移、复帧和左右镜像。每帧重新解码并检查染色未越出对应彩色材质。示例色按原生图层顺序叠放，用于检视冠饰、面部和鞋面。实际选色及换装后遮挡待客户端验收。[原色与示例染色对照](native-contact.png)

固定包和装配包均使用隔离副本验证试装、重装、读回和逐字节恢复。[固定包夹具](diao-role2-dye-stock-v1/fixture-receipt.json) · [装配包夹具](diao-role2-dye-active-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-diao-chan-native-locomotion-dye-v1/prepare.py --fixture --check
```
