# 丹穗卷角豚的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25910 的四级登记为 Model 119、七级登记为 Model 120。原创脸部、短蹄和圆肩参考项目 [桃玉小豚](../../items/petcards/icons/28035-peach-jade-pig-affinity-card.png)，金红折光和叶青鞍饰参考 [金花环](../../items/hats/cloud-roaming-a/35-golden-blossom-wreath.png)。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 119 | 圆肚、柿红短耳和小尾结。短蹄按对角相位交替收放。 | [站立](119/stand/contact.png) · [行走](119/walk/contact.png) |
| 七级 Model 120 | 分节长卷角、铜扣和青叶鞍。四蹄有独立支撑，角尖和尾结随相位摆动。 | [站立](120/stand/contact.png) · [行走](120/walk/contact.png) |

四条松散 BGRA 资源共 96 帧。保留原生画布和各帧边界、挂点、复帧与镜像，地影使用各模型原先的独立位置。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长和播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-persimmon-boar-v1/prepare.py --check
```
