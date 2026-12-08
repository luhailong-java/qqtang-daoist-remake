# 琥花小灵的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25045 的四级登记为 Model 71，七级登记为 Model 72。两级原创造型以 [莲纹小灵项目原画](../../creatures/spring-native-lotus-lantern-role126-v1/30078-idle.png) 的面部和花苞体态，以及 [金花环](../../items/hats/cloud-roaming-a/35-golden-blossom-wreath.png) 的琥金花瓣和绿萼为参考。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 71 | 小花苞帽、浅金短瓣和叶萼。悬停时花瓣轻收，漂移时花瓣交替展开。 | [悬停](71/stand/contact.png) · [漂移](71/walk/contact.png) |
| 七级 Model 72 | 冠萼更高，长花瓣展开，内外花瓣呈金色及铜红两层。脚尖随上下相位掠过地面影。 | [悬停](72/stand/contact.png) · [漂移](72/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。花苞形体与地影按源轨分别定位，保留 71 的离地距离及 72 的近地交叠相位。画布、帧边界、挂点、复帧和原生镜像均逐帧保留。隔离安装、重复应用与逐字节恢复通过。实机召唤、成长和实际动画播放待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-amber-blossom-v1/prepare.py --check
```
