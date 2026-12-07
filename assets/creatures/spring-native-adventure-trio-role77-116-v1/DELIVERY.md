# 瓢甲圆丁、松果小傀与墨角蝠童

瓢甲圆丁（30049，私有外观 17 / 21701）和松果小傀（30059，38 / 23801）已完成各 6 帧待机、24 帧四向行走、9 帧退场，分别用于 1608 和 1611 的 1 处放置。离线装配在已装配其他原创外观的 1611 上叠装，并核对重复安装、封包读回和精确回滚。 [装配清单](appearance-manifest.json) · [离线装配回执](appearance-fixture-receipt.json)

墨角蝠童（30068）已完成六拍待机、24 帧四向行走和九拍退场。1618 的一处、1619 的三处均改用私有外观 184 / 38401，保持原 ImageID 116 的三位宽度。走姿原画用内置图片工具生成，补绘反脚抬起、下探和落地三个动作相，西向沿用原生东向镜像。两张地图、私有角色配置和三个动作包均已从指定客户端读回。 [补充清单](supplemental/appearance-manifest.json) · [隔离装配及回退](supplemental/appearance-fixture-receipt.json) · [指定客户端读回](supplemental/installation-receipt.json)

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
| [墨角蝠童走姿](30068-walk.png) | 东、北、南第一组迈步 | [提示词](30068-walk-built-in-prompt.txt) · [回执](30068-walk.png.generation.json) |
| [墨角蝠童换脚](30068-walk-repair.png) | 东、北、南反脚迈步，入原生帧窗前清理低透明度背景 | [提示词](30068-walk-repair-prompt.txt) · [回执](30068-walk-repair.png.generation.json) |
| [墨角蝠童退场](30068-ends.png) | 收翼缩拢后沿画窗上移消隐 | [回执](30068-ends.png.generation.json) |

三只怪物共装配九条动作资源、117 个非空帧位。西向沿用原生东西镜像，待机和行走保留 120×120 画布，退场保留 120×192 画布及其逐拍收窄的原生帧窗。实际对局节拍待实机观察。

| 角色 | 原生待机 | 原生四向走姿 | 原生退场 |
| --- | --- | --- | --- |
| 瓢甲圆丁 | [图册](17/stand-contact.png) | [图册](17/walk-contact.png) | [图册](17/die-contact.png) |
| 松果小傀 | [图册](38/stand-contact.png) | [图册](38/walk-contact.png) | [图册](38/die-contact.png) |
| 墨角蝠童 | [图册](supplemental/184/stand-contact.png) | [图册](supplemental/184/walk-contact.png) | [图册](supplemental/184/die-contact.png) |

[逐帧画窗、轴心、图源与镜像位置](render-evidence.json)

用 `agent-sprite-forge` 环境的 Python 执行 `python -B assets/creatures/spring-native-adventure-trio-role77-116-v1/prepare.py --supplemental --check` 可复验墨角蝠童的补充清单和原生输出。单独使用 `--check` 可复验瓢甲圆丁和松果小傀的原生输出。
