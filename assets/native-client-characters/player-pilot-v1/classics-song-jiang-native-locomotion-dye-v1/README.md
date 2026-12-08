# 宋江四向站走的原生染色

Role9 的发和衣各有四向站立与行走的原生染色资源，共 4 条路径、56 帧。发层只处理乌巾顶部，衣层只处理下摆的墨玉织物。金云扣、文卷、肤色、短髭和下摆滚边保留原色。帽、脸和鞋的站走染色路径在固定包与指定客户端均无登记。 [原生路由和原创来源](routing-evidence.json)

发层的彩色窗和染色窗一致。衣层 28 个原生染色窗均与彩色窗不同，各帧使用自身的带符号偏移对齐。示例染色的合成预览来自四层原创图，实际选色及装备叠层待实机验收。 [原色与示例染色](native-contact.png)

固定包与装配包的隔离副本各完成对象替换、逐帧读回、重复安装和恢复。 [固定包夹具](song-jiang-role9-dye-stock-v1/fixture-receipt.json) · [装配包夹具](song-jiang-role9-dye-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-locomotion-dye-v1/prepare.py --fixture --check
```
