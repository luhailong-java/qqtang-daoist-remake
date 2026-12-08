# 绯缎灵狐的四级和七级原生动作

绯缎灵狐为《灵葫大作战》新设计。固定 `config/PetCfg.ini` 将 Pet25906 的四级登记为 Model 111、七级登记为 Model 112。幼体是杏绯短足狐，成体配绢缎胸饰与三条纵向飘带。正侧背独立原画分别配准到原生方向，四足和身后绢缎分别摆动。

| 阶段 | 对局动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 111 | 青玉小结与短卷尾，交替抬足、行走及停歇。 | [站立](111/stand/contact.png) · [行走](111/walk/contact.png) |
| 七级 Model 112 | 金边绯缎拖带随步幅摆动，前后足交替支撑，后视可以看见分开的绢带末端。 | [站立](112/stand/contact.png) · [行走](112/walk/contact.png) |

内置 ImageGen 实际传入[墨角灵狐原画](../../characters/motion-generated/transformations/avatar-42-ink-horn-fox/master.png)参考狐耳、眼睛、绒边及金玉纹样，传入[桃纹灵鹿四足原画回读](../spring-native-pet-growth-peach-deer-v1/32/walk/contact.png)参考四足稳定位置与四向比例。[透明六视图母稿](master.png)、[生成回执](generation.json)及[实际提示词](prompt.txt)均保存在当前目录。

96 个原生 BGRA 帧位，保留接地位置、朝向、偏移和复帧关系。逐帧回读、隔离安装、重复应用及还原已通过。成长切换、召唤与对局步态待实机验收。 [配置和逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-vermilion-fox-v1/prepare.py --check
```
