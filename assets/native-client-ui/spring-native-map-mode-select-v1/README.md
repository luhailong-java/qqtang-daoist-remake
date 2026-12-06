# 原生大厅地图模式图标

大厅房间卡、玩法筛选和房间选图用的 35 个原生图标已导出。17 个大图和 18 个小图覆盖 19 类。6 个玩法沿用项目现有圆形玉金徽章，另外 13 类新画于同一透明图集。 [大图与小图实际像素预览](contact.png)

| 类别 | 大厅房间卡 | 筛选和选图 | 使用的原创外观 |
| --- | --- | --- | --- |
| 全部地图 | — | [all](decoded/icon/all.png) | 四格玉牌 |
| 踢炸弹 | [bomb](decoded/bigIcon/bomb.png) | [bomb](decoded/icon/bomb.png) | 既有踢射糖泡 |
| 推箱子 | [box](decoded/bigIcon/box.png) | [box](decoded/icon/box.png) | 既有朱砂礼匣 |
| 抢包子 | [bun](decoded/bigIcon/bun.png) | [bun](decoded/icon/bun.png) | 既有竹屉包子 |
| 沙漠 | [desert](decoded/bigIcon/desert.png) | [desert](decoded/icon/desert.png) | 暖日和沙丘 |
| 野外 | [field](decoded/bigIcon/field.png) | [field](decoded/icon/field.png) | 草芽 |
| 机械世界 | [machine](decoded/bigIcon/machine.png) | [machine](decoded/icon/machine.png) | 铜芯齿环 |
| 比武 | [match](decoded/bigIcon/match.png) | [match](decoded/icon/match.png) | 既有交叉练习棍 |
| 矿洞 | [mine](decoded/bigIcon/mine.png) | [mine](decoded/icon/mine.png) | 青晶簇 |
| 普通 | — | [normal](decoded/icon/normal.png) | 既有双糖泡 |
| 功夫 | [pig](decoded/bigIcon/pig.png) | [pig](decoded/icon/pig.png) | 团猪印 |
| 探险 | [pve](decoded/bigIcon/pve.png) | — | 既有暖金灯笼 |
| 随机地图 | [rand](decoded/bigIcon/rand.png) | [rand](decoded/icon/rand.png) | 象牙骰 |
| 英雄传说 | [sculpture](decoded/bigIcon/sculpture.png) | [sculpture](decoded/icon/sculpture.png) | 仪式面具像 |
| 雪地 | [snow](decoded/bigIcon/snow.png) | [snow](decoded/icon/snow.png) | 六瓣银雪 |
| 糖客战 | [tank](decoded/bigIcon/tank.png) | [tank](decoded/icon/tank.png) | 玉色糖客战小车 |
| 城镇 | [town](decoded/bigIcon/town.png) | [town](decoded/icon/town.png) | 朱柱白檐门 |
| 夺宝 | [treasure](decoded/bigIcon/treasure.png) | [treasure](decoded/icon/treasure.png) | 暖金藏匣 |
| 水面 | [water](decoded/bigIcon/water.png) | [water](decoded/icon/water.png) | 青玉河湾 |

原生大厅的 `updateRoom` 按地图类型选择 `map/bigIcon/%s.img`。大厅玩法筛选的初始化、滚动和点击函数，以及房间选图列表和对局地图编号更新函数，均引用 `map/icon/%s.img`。用途通过固定版本的独立常量树解析和地图注册表核对。清单登记 35 条实际路径、原生帧偏移、画布、图像编码和 SHA-256。图标均保留其原始 68 字节头，含 34 条 RGB565 加透明通道图和一条 BGRA 图。 [资源清单](manifest.json) · [原生资源合同](source-contract.json)

## 逐图来源

[分类徽章图集](category-master-v1.png) 实际传入以下三张参考。生成工具未返回模型或质量字段。 [生成回执](category-master-v1.png.generation.json) · [实传参数](category-submission-v1.json) · [返回字段](category-result-v1.json)

| 实传参考绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/references/image/current-20261127/01-mail-event.png` | 纸绢暖底上的图标层级与暖金配色 |
| `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` | 深玉界面、暖金细边以及深背景辨识度 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-mode-badges-v1/mode-atlas.png` | 同功能圆徽形态、图标的原画线条宽度及剪影 |

新画格按图集排列。第一行是夺宝、英雄传说、机械世界、糖客战。第二行是随机地图、功夫、水面、野外。第三行是城镇、沙漠、矿洞、雪地。第四行第一格是全部地图。每个新的原生行都在清单中保留了对应裁切矩形与回执引用。沿用的六个类别从对应的原创透明徽章做等比适配。 [既有玩法徽章逐图来源](../../ui/spring-mode-badges-v1/REFERENCE_IMAGES.md)

## 复验

```powershell
python -B assets/native-client-ui/spring-native-map-mode-select-v1/prepare.py --check --fixture
```

隔离环境通过 35 条松散资源预核、替换、重复安装、回滚与字节比对。制作时额外确认本机 35 条安装前源资源均与固定归档一致。原生客户端运行画面和用户实机验收仍待核对。 [隔离安装回执](fixture-receipt.json)
