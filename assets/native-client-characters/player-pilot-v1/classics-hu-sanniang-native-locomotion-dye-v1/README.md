# 扈三娘四向站走的原生染色

Role18 的发、帽、衣共有 6 条原生站走染色资源、84 个非空帧。帽层只染红绶的布面，发层只染发束，衣层只染腰带以下的绿布。金冠、玉额饰、肩甲、金属护手、刀刃和肤色保留原色。脸层及鞋层的四条站走 `_m` 在原生资源表中不存在。 [路由与材质记录](routing-evidence.json)

衣层 28 帧、帽层 26 帧的原生染色窗与彩色窗不同。两层按各自的偏移裁配，保留帧窗、帧组、镜像与模式 3 编码。预览只叠放项目自有彩色图和染色层。实际染色及叠穿待实机验收。 [原色与染色对照](native-contact.png)

固定包隔离试装、读回、重复应用与逐字节恢复均通过。 [固定装配清单](hu-sanniang-role18-dye-stock-v1/manifest.json) · [固定包夹具回执](hu-sanniang-role18-dye-stock-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-hu-sanniang-native-locomotion-dye-v1/prepare.py --fixture --check
```
