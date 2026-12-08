# 灵芽、幼犬、幼鹤和幼龙的四级动作

固定 `config/PetCfg.ini` 将每种宠物的四级及七级登记到独立模型。六款幼体保留四级的原生站走位置和姿态窗口。原创细节按项目已完成的七级形态分别取材，新增幼体轮廓和独立动作。

| 四级模型 / 七级模型 | 固定宠物类型 | 新形态与原创参考 | 原生回读 |
| --- | --- | --- | --- |
| 13 青胚灵芽 / 14 青蔬灵芽 | 25007 | 两片胚叶分开摆动，根脚轮流离地，绳结留在幼态根颈。[七级的叶片、结绳参考](../../native-client-ui/extra-icons-v1/painted-cells/class-015.png) | [站立](13/stand/contact.png) · [行走](13/walk/contact.png) |
| 15 碧芽幼龙 / 16 翠翼灵龙 | 25008 | 圆头、未长成的短角、细环尾和小蝶翼。左右翅分别收展。[七级青鳞与翼膜原画](../../native-client-ui/extra-icons-v1/painted-cells/class-016.png) | [盘旋](15/stand/contact.png) · [飞行](15/walk/contact.png) |
| 17 杏团幼犬 / 18 金铃灵犬 | 25009、25024 | 杏绒耳低垂，幼犬绳结系在颈部，步行时四足交替、尾尖回摆。[七级杏绒原画](../../native-client-ui/extra-icons-v1/painted-cells/class-017.png) | [站立](17/stand/contact.png) · [行走](17/walk/contact.png) |
| 19 金绒幼鹤 / 20 金冠灵鹤 | 25010、25026 | 短颈、团状绒翎与环状小杖，踏步时屈腿和低头。[七级金冠和朱绢原画](../../native-client-ui/extra-icons-v1/painted-cells/class-019.png) | [站立](19/stand/contact.png) · [行走](19/walk/contact.png) |
| 21 碧绒幼鹤 / 22 碧杖灵鹤 | 25011、25027 | 玉青冠、双片披肩和缩短的小云杖，以更窄的身体做小步交替。[七级玉色与粉绢原画](../../native-client-ui/extra-icons-v1/painted-cells/class-020.png) | [站立](21/stand/contact.png) · [行走](21/walk/contact.png) |
| 23 绛芽幼龙 / 24 绛翼灵龙 | 25012 | 绯翅斑、尖芽短角和小卷尾，前后高度依照原生飞行位置。[七级绯鳞及翼斑原画](../../native-client-ui/extra-icons-v1/painted-cells/class-021.png) | [盘旋](23/stand/contact.png) · [飞行](23/walk/contact.png) |

12 项松散站走图共 280 帧位。灵芽站姿保留 16 帧，行走保留 27 × 37 声明画布。其余资源保留 100 × 100 声明画布。96 个幼龙飞行帧都单独按原生窗口还原身体高度及地面投影。逐帧核对四向索引、偏移、几何、透明度和复帧。隔离安装、重复应用及还原通过，成长触发、召唤和对局播放仍待实机验收。 [固定配置与逐帧证据](overlay/art-evidence.json) · [源契约](overlay/source-contract.json) · [安装清单](junior-pets-second-loose-transaction-v1/manifest.json) · [隔离回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-junior-second-v1/prepare.py --check
```
