# 霜灯雪灵的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25042 的四级登记为 Model 65，七级登记为 Model 66。原创画法取材于项目的 [节庆雪人](../../maps/box/pieces/14125-festival-snowman-v2.png) 和 [探险雪人](../../maps/exploration/pieces/16213-shovel-snowman.png)，延续冰蓝雪身和暖色腮鼻，加入青绢围领、冰晶帽和胸灯。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 65 | 双雪球身、低冰帽、短雪掌。两足错开，围巾和手掌随原生步态轻摆。 | [站立](65/stand/contact.png) · [行走](65/walk/contact.png) |
| 七级 Model 66 | 高冰冠、长绢尾、枝臂和琥珀灯扣。枝臂伸展幅度加大，踏步时两雪足交替支撑。 | [站立](66/stand/contact.png) · [行走](66/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。画布、帧边界、挂点、复帧和原生镜像逐帧保留，雪身与地影沿用各自的位置。隔离安装、重复应用与逐字节恢复通过。实机召唤、成长和实际动画播放待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-frost-lantern-v1/prepare.py --check
```
