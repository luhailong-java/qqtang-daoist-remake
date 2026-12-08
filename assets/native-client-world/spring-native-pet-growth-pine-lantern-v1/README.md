# 松灯灵树的四级和七级原生动作

固定 `config/PetCfg.ini` 将 Pet25902 的四级、七级分别登记为 Model 103 和 104。两套原画为《灵葫大作战》原创。幼芽佩小松灯，成体独立长出三层针叶冠、树枝提灯和分开承重的根足。向右采用生图中侧面的同形镜像，向背使用单独的背面图。

| 阶段 | 原生动作 | 逐帧回读 |
| --- | --- | --- |
| 四级 Model 103 | 两叶幼芽站立和短根步行，叶冠及根足分别偏摆。 | [站立](103/stand/contact.png) · [行走](103/walk/contact.png) |
| 七级 Model 104 | 三层树冠、木纹树身和挂灯宽枝。按原生帧位交替抬根，冠梢独立摆动。 | [站立](104/stand/contact.png) · [行走](104/walk/contact.png) |

内置 ImageGen 实际传入[探索玉树原画](../../maps/spring-native-exploration-jade-tree-16110-v1/native-contact.png)参考树冠层次与绿玉阴影，传入[青蔬灵芽原画](../../native-client-ui/extra-icons-v1/painted-cells/class-015.png)参考幼态比例和根脚。实际输入路径、提示词及哈希见[生成回执](generation.json)和[完整提示词](prompt.txt)。[透明六视图母稿](master.png)已纳入当前目录，逐帧采用独立根足步相与枝梢摆幅。

四项 BGRA 松散资源共 96 帧，保留原生画布、帧偏移、方向、复帧和接地窗口。原生回读、隔离安装、重复应用及逐字节恢复通过。召唤、成长切换和对局播放待实机验收。 [逐帧与配置证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-pine-lantern-v1/prepare.py --check
```
