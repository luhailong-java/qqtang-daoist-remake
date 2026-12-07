# 簧钟蛙侯原生站立与行走

机械王国探险 1614 关只有一个 `NPCID=30042`、`ImageID=104` 的首领。《固定版》由 `player104.ini` 独占 `cloth18505`，现有站立和行走两条资源均指向 120 × 120、四组六相的同一序列。首组保留六幅独立画面，其余三组逐相使用首组的水平镜像。两条资源共覆盖 48 个非空帧位，准确保持 18 对镜像和六组原生重复关系。 [关卡绑定与逐帧尺寸](art-evidence.json) · [原生尺寸总览](native-contact.png)

铜钟冠、碧玉蛙身、奶白下颌、金边云纹衣和翡翠木槌均延续原有设计。步态交替露出两只蹼脚的脚底，在落脚之间压低袍身以表现蛙侯的体重。原生画窗、可见边界、编码、落脚线和每相偏移全部保留。 [30042 原画](../../maps/exploration/creatures/30042-master-v1.png) · [铜炉龟君步态参考](../spring-native-copper-furnace-tortoise-role102-v1/native-contact.png)

| 逐图 | 用途 | 生成记录 |
| --- | --- | --- |
| [正面六相母版](front-master.png) | 交替抬脚、承重、落脚。首组采用该图，后三组按原生关系镜像。 | [实际参考、摘要及工具输出名](front-master.png.generation.json) · [提示词](front-master.prompt.txt) |
| [东偏三分之四母版](side-master.png) | 镜头比对样张。原生其余三组共享首组六相的镜像，游戏内采用正面母版。 | [实际参考、摘要及工具输出名](side-master.png.generation.json) · [提示词](side-master.prompt.txt) |

| 首组六相 | 原生回读 |
| --- | --- |
| 双蹼回中 | [00](frames/00.png) |
| 画面左蹼抬起 | [01](frames/01.png) |
| 左蹼接地 | [02](frames/02.png) |
| 重心转移 | [03](frames/03.png) |
| 画面右蹼抬起 | [04](frames/04.png) |
| 右蹼接地 | [05](frames/05.png) |

隔离检查核对容器写入、48 个帧位回读、幂等与还原。原生对局的逐帧节拍和现场画面待复验。 [原生 IMG](bell-crown-frog.img) · [隔离接入清单](bell-crown-frog-fixture-v1/manifest.json) · [隔离接入回执](bell-crown-frog-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-bell-crown-frog-role104-v1/prepare.py --fixture --check
```
