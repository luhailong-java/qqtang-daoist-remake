# 春节六种玩法徽章

普通竞技、比武、抢包山、热血足球、推箱子和合作探险各有一枚道家 Q 版玉金徽章。徽章分别取双糖泡、交叉练习棍、竹屉包子、带踢射尾迹的糖泡、朱砂礼匣推移和暖金灯笼。对应大厅邀约卡、玩法筛选和房间的现有玩法标签，实际名称继续使用各模式的文本。

| 玩法 | 模式 ID | 128 × 128 RGBA |
| --- | --- | --- |
| 普通竞技 | `classic` | [双糖泡](classic.png) |
| 比武 | `brawl` | [交叉练习棍](brawl.png) |
| 抢包山 | `bun` | [竹屉包子](bun.png) |
| 热血足球 | `soccer` | [踢射糖泡](soccer.png) |
| 推箱子 | `push` | [礼匣推移](push.png) |
| 合作探险 | `adventure` | [暖金灯笼](adventure.png) |

[六格图集](mode-atlas.png) 从左到右、从上到下按上表排列。[缩放对照](scale-preview.png) 在暖纸绢及深玉绿上展示 16、24 和 32 像素。导出使用生成图的实际 Alpha，去除低透明度外溢，保留徽章内部颜色，统一到图标画布尺寸。画面及实际界面叠层待用户目验，Unity 接入沿用项目分工。

`python -B assets/ui/spring-mode-badges-v1/prepare.py --check` 使用 Pillow 13 复验两次实传参考、源图链、透明图标、图集切片以及 16 像素缩放差异。 [逐图实际参考与生成回执](REFERENCE_IMAGES.md) · [图标坐标和哈希](manifest.json)
