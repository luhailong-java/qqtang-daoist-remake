# 箬鼓竹灵的两级原生动作

箬鼓竹灵是为《灵葫大作战》绘制的新物种。固定 `config/PetCfg.ini` 把 Pet25015 的四级分配到 Model 29，七级分配到 Model 30。两级都用二足站走，保留原生落位、原生图幅和四向复帧。

| 阶段 | 新造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 29 | 芽叶头冠、窄竹衣、朱色小鼓和单鼓槌，双脚交替起落。 | [站立](29/stand/contact.png) · [行走](29/walk/contact.png) |
| 七级 Model 30 | 新长竹节冠及护肩，扩展金边双环鼓和双鼓槌。手臂与抬脚相错摆动，背面露出朱带与鼓绊。 | [站立](30/stand/contact.png) · [行走](30/walk/contact.png) |

| 项目参考 | 实际用途 |
| --- | --- |
| [栗叶灵童原画](../../native-client-ui/extra-icons-v1/painted-cells/class-014.png) | 幼态眼口比例、叶顶和温润材质 |
| [朱砂鼓原画](../../maps/spring-native-town-drum-desert-cloudstone-v1/3004/stand-00.png) | 朱色鼓面、金边与结绳参考 |

四项松散站走资源共 96 帧位。检查包括原生窗口、偏移、RGB565/A32、四向复帧、隔离安装、重复应用和还原。宠物成长及对局播放仍待实机验收。 [配置、参考与逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-bamboo-drum-v1/prepare.py --check
```
