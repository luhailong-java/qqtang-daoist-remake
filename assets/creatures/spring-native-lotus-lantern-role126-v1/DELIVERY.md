# 抱籽莲童和云囊灯妖

固定版两种怪物均使用 126。抱籽莲童（30078）改用 `player155.ini` 和 `cloth35501`，覆盖 14 个放置。云囊灯妖（30079）改用 `player156.ini` 和 `cloth35601`，覆盖 7 个放置。六张关卡共保留 21 个原始怪物记录的位置、属性和行为字段。已有的苔玉石灵与砂尾灵狸改动可在重合关卡同时生效。 [精确绑定](appearance-manifest.json) · [重合关卡安装及还原复验](appearance-fixture-receipt.json)

| 生成原画 | 游戏中用途 | 实际参考与输出回执 |
| --- | --- | --- |
| [抱籽莲童正面待机](30078-idle.png) | 双脚站定、莲叶微摆，第三拍闭眼 | [回执](30078-idle.png.generation.json) |
| [抱籽莲童四向第一半步](30078-half1.png) | 承重、前迈及落脚，保留莲籽与手持叶杵 | [回执](30078-half1.png.generation.json) |
| [抱籽莲童四向第二半步](30078-half2.png) | 换脚并回到下一个步幅 | [回执](30078-half2.png.generation.json) |
| [云囊灯妖正面待机](30079-idle.png) | 绳结、玉流苏轻摆，第三拍闭眼 | [回执](30079-idle.png.generation.json) |
| [云囊灯妖四向第一半步](30079-half1.png) | 承重、抬脚及落脚，保留灯笼绢面和木槌 | [回执](30079-half1.png.generation.json) |
| [云囊灯妖四向第二半步](30079-half2.png) | 另一脚承重，流苏跟随重心回摆 | [回执](30079-half2.png.generation.json) |

两只各六张待机与四向各六张步态，共 60 个可见帧位。原位画窗与偏移不变，侧向在矮画窗内等比缩放并对齐落脚线。实际对局节拍仍待观察。 [抱籽莲童待机](155/stand-contact.png) · [抱籽莲童四向](155/walk-contact.png) · [云囊灯妖待机](156/stand-contact.png) · [云囊灯妖四向](156/walk-contact.png) · [原生逐帧证据](render-evidence.json) · [指定客户端读回](installation-receipt.json)
