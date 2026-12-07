# 瓢甲圆丁、松果小傀与墨角蝠童

瓢甲圆丁（30049，私有外观 17 / 21701）和松果小傀（30059，38 / 23801）已完成各 6 帧待机、24 帧四向行走、9 帧退场，分别用于 1608 和 1611 的 1 处放置。离线装配在已装配其他原创外观的 1611 上叠装，并核对重复安装、封包读回和精确回滚。 [装配清单](appearance-manifest.json) · [离线装配回执](appearance-fixture-receipt.json)

墨角蝠童（30068）已完成待机与退场的 15 个原生帧位，备稿预览沿用 39 / 23901。补充装配使用私有外观 184 / 38401，使战场中的 ImageID 与原 116 保持同样的三位宽度。待补 [走姿原画](30068-walk-prompt.txt) 包含东、北、南三组各 6 帧，西向由东向镜像。走姿生成返回 HTTP 429，宿主报出的额度恢复时间是纽约时间 2026-12-07 22:52:56。走姿通过检验后再装配 1618 的 1 处、1619 的 3 处放置。

| 逐张绘制原画 | 游戏中用途 | 实际输入与生成回执 |
| --- | --- | --- |
| [瓢甲圆丁待机](30049-idle.png) | 闭合红甲、短木杵与卷触角，原地眨眼呼吸 | [回执](30049-idle.png.generation.json) |
| [瓢甲圆丁走姿](30049-walk.png) | 东向、北向全循环与南向前半步，保留圆甲与木杵 | [回执](30049-walk.png.generation.json) |
| [瓢甲圆丁正向补帧](30049-front-repair.png) | 正向后半步换到另一脚抬起、下探与接触 | [回执](30049-front-repair.png.generation.json) |
| [瓢甲圆丁退场](30049-ends.png) | 身体与圆甲收拢后化为小片上浮 | [回执](30049-ends.png.generation.json) |
| [松果小傀待机](30059-idle.png) | 木纹松果层、针叶和弯枝，原地眨眼呼吸 | [回执](30059-idle.png.generation.json) |
| [松果小傀走姿](30059-walk.png) | 东、北、南三机位迈步，按根脚落地顺序重排北向与南向原画 | [回执](30059-walk.png.generation.json) |
| [松果小傀退场](30059-ends.png) | 收身后留松果木片和一束针叶向上散开 | [回执](30059-ends.png.generation.json) |
| [墨角蝠童待机](30068-idle.png) | 大蝠耳、浅翼膜、原执木槌，原地眨眼呼吸 | [回执](30068-idle.png.generation.json) |
| [墨角蝠童退场](30068-ends.png) | 收翼缩拢后沿画窗上移消隐 | [回执](30068-ends.png.generation.json) |

已装配的 6 套动作资源共 78 个非空帧位。西向沿用原生东西镜像，待机和行走保留 120×120 画布，退场保留 120×192 画布以及向上收窄的原生帧窗。实际对局节拍待实机观察。

| 角色 | 原生待机 | 原生四向走姿 | 原生退场 |
| --- | --- | --- | --- |
| 瓢甲圆丁 | [图册](17/stand-contact.png) | [图册](17/walk-contact.png) | [图册](17/die-contact.png) |
| 松果小傀 | [图册](38/stand-contact.png) | [图册](38/walk-contact.png) | [图册](38/die-contact.png) |
| 墨角蝠童 | [待装配图册](39/stand-contact.png) | 待出图 | [待装配图册](39/die-contact.png) |

[逐帧画窗、轴心、图源与镜像位置](render-evidence.json)

补齐墨角蝠童走姿原画和对应工具回执后，用 `agent-sprite-forge` 环境的 Python 运行 `python -B assets/creatures/spring-native-adventure-trio-role77-116-v1/prepare.py --supplemental`。补充清单写入 `supplemental/appearance-manifest.json`，只收录墨角蝠童的 4 处放置。加上 `--check` 复验构建，再将补充清单放入包含既有外观的离线夹具，检验叠装、重复安装、读回和精确回滚。单独使用 `--check` 可复验已装配的瓢甲圆丁、松果小傀批次及当时的在制预览。
