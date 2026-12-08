# 琥羽枭灵的四级和七级原生动作

琥羽枭灵为《灵葫大作战》新设计。固定 `config/PetCfg.ini` 将 Pet25901 的四级登记为 Model 101、七级登记为 Model 102。四级有琥羽、短额绒和圆颊，七级长出青墨羽冠、玉扣和层叠长翼。独立正、侧、背原画映射到原生四向位置，展翼和尾羽分别摆动。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 101 | 短翼收展、缩爪悬停及分离地影。 | [悬停](101/stand/contact.png) · [飞行](101/walk/contact.png) |
| 七级 Model 102 | 长羽偏转，分方向开合，羽冠与尾羽保留各自轮廓。 | [悬停](102/stand/contact.png) · [飞行](102/walk/contact.png) |

内置 ImageGen 实际传入[夜翎骨鸮四向原画](../../creatures/spring-native-adventure-late-roles81-136-v1/208/walk-contact.png)参考鸮类眼盘和羽层，传入[织彩灵雀成体动作](../spring-native-pet-growth-woven-sunbird-v1/64/walk/contact.png)参考展翼和收翼的形态。[透明六视图母稿](master.png)、[生成回执](generation.json)与[实际提示词](prompt.txt)均保存在当前目录。

96 个原生 BGRA 帧位，保留悬浮主体、独立地影、朝向、偏移和复帧关系。逐帧回读、隔离安装、重复应用及还原已通过。成长切换、召唤与飞行播放待实机验收。 [配置和逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-amber-owl-v1/prepare.py --check
```
