# 绯翎果灵的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25907 的四级登记为 Model 113、七级登记为 Model 114。原创果身取材于项目 [梅花原画](../../ui/spring-festival-v1/ornaments/plum-blossom.png) 的绯色瓣缘和 [灯盏原画](../../items/profile-frames/elemental-medals/2399-lantern.png) 的金托与暖光。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 113 | 珠果、短翎瓣和小金冠。展开浅色瓣翼时按原生位置起伏。 | [站立](113/stand/contact.png) · [移动](113/walk/contact.png) |
| 七级 Model 114 | 长果身、双层翼瓣、青叶金冠与腹部金托。翼尖与内层翎瓣分别摆动。 | [站立](114/stand/contact.png) · [移动](114/walk/contact.png) |

四条松散 BGRA 资源共 96 帧。果身和浅灰地影按原生窗口绘制，保留帧边界、挂点、镜像及复帧。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长与节拍仍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [独立清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-rose-pinion-v1/prepare.py --check
```
