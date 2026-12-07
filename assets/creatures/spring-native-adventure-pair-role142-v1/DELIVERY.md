# 昼羽雪雀和岚羽巡雀

昼羽雪雀（30112）使用 `player164.ini` 和 `cloth36401`，覆盖 5 个放置。岚羽巡雀（30113）使用 `player165.ini` 和 `cloth36501`，覆盖 11 个放置。两种雀原先共用 142 号外观。五张关卡只修改对应记录的外观号，保留原来的位置和行为。 [角色与关卡绑定](appearance-manifest.json)

| 生成原画 | 游戏中用途 | 实际参考与输出回执 |
| --- | --- | --- |
| [昼羽雪雀待机](30112-idle.png) | 白羽起伏与眨眼，保留玉青围巾和手持短笛 | [回执](30112-idle.png.generation.json) |
| [昼羽雪雀四向步态](30112-walk.png) | 四个方向的接地、提足与换重心，保留雪白羽冠和短笛 | [回执](30112-walk.png.generation.json) |
| [岚羽巡雀待机](30113-idle-clean.png) | 清理轮廓外白光后的闭眼与复位，保留深蓝玉羽、云纹额饰和右侧哨笛 | [回执](30113-idle-clean.png.generation.json) |
| [岚羽巡雀四向步态](30113-walk.png) | 四向低步幅前进，翅膀配合承重，保留哨笛和金边尾羽 | [回执](30113-walk.png.generation.json) |
| [岚羽巡雀待机初稿](30113-idle.png) | 清洁轮廓所用的原画，保留三相姿态出处 | [回执](30113-idle.png.generation.json) |

每只对应 6 个正面待机帧位和 24 个四向行走帧位。按原生重复关系复用画面，确保北向末组仍使用首姿。画窗与偏移保持原位，雀身等比缩放并对齐落脚线。 [雪雀待机](164/stand-contact.png) · [雪雀四向](164/walk-contact.png) · [巡雀待机](165/stand-contact.png) · [巡雀四向](165/walk-contact.png) · [逐帧证据](render-evidence.json)

离线夹具覆盖安装、重复安装、读取与还原。原生对局节拍待运行验收。 [离线夹具回执](appearance-fixture-receipt.json)
