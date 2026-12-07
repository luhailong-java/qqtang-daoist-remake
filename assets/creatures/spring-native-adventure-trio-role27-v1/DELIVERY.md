# Role27 怪物动作交付

| 怪物 | 固定战场与放置 | 私有角色和衣身 | 正式原画 | 交付进度 |
| --- | --- | --- | --- | --- |
| 30048 枫甲螳童 | 1608，6 处 | 66 / 26601 | [枫甲螳童](../../maps/exploration/creatures/30048-master-v1.png) | 六项原生动作已装配并读回 |
| 30052 玉苔蛙童 | 1609，4 处 | 52 / 25201 | [玉苔蛙童](../../maps/exploration/creatures/30052-master-v1.png) | 六项原生动作通过离线夹具 |
| 30054 青瓦檐灵 | 1610，4 处 | 53 / 25301 | [青瓦檐灵](../../maps/exploration/creatures/30054-master-v1.png) | 六项原生动作已装配并读回 |

玉苔蛙童的四向待机、四向行走、触发、退场、哭和失败共 6 个原生资源、84 个有效绘制槽，覆盖战场 1609 的 4 处位置。四向站姿和行走均以固定源 `cloth12701` 读回核对东、北、西、南。固定源槽数为 4、24、20、12、12、12。退场、哭和失败共用同一套原创退场帧，末四帧脱离本体的淡影沿用原版渐隐节奏，编码后读回的上方淡影峰值 alpha 依次为 112、72、48、24。固定源缺少 `wait` 和 `win`。客户端实际对局的动作和节拍待目验。

## 逐图原始素材

逐图回执记录实际传入的正式原画、动作风格参考、提示词、时间、源文件名及 SHA-256。配置目标为 Images 2.6 Sunburst、`max`，宿主未披露实际调用模型和画质。 [当次配置](generation-settings.json)

| 怪物 | 原图 | 游戏用途 | 回执 |
| --- | --- | --- | --- |
| 枫甲螳童 | [30048-half1.png](30048-half1.png) | 四向站姿、第一迈步和交接 | [回执](30048-half1.png.generation.json) |
| 枫甲螳童 | [30048-half2.png](30048-half2.png) | 四向换脚、另一侧迈步和收步 | [回执](30048-half2.png.generation.json) |
| 枫甲螳童 | [30048-north-exchange.png](30048-north-exchange.png) | 北向换脚和回收 | [回执](30048-north-exchange.png.generation.json) |
| 枫甲螳童 | [30048-retreat.png](30048-retreat.png) | 收伏原身、淡金枫叶形残影升起 | [回执](30048-retreat.png.generation.json) |
| 玉苔蛙童 | [30052-half1.png](30052-half1.png) | 四向站姿、第一迈步和交接 | [回执](30052-half1.png.generation.json) |
| 玉苔蛙童 | [30052-half2.png](30052-half2.png) | 四向换脚、另一侧迈步和收步 | [回执](30052-half2.png.generation.json) |
| 玉苔蛙童 | [30052-north-exchange.png](30052-north-exchange.png) | 北向换脚和回收 | [回执](30052-north-exchange.png.generation.json) |
| 玉苔蛙童 | [30052-trigger.png](30052-trigger.png) | 前向蹲身、张嘴惊呼和回稳 | [回执](30052-trigger.png.generation.json) |
| 玉苔蛙童 | [30052-retreat.png](30052-retreat.png) | 抱勺落地、苔蛙轮廓残影升起 | [回执](30052-retreat.png.generation.json) |
| 青瓦檐灵 | [30054-half1.png](30054-half1.png) | 四向站姿、第一迈步和交接 | [回执](30054-half1.png.generation.json) |
| 青瓦檐灵 | [30054-half2.png](30054-half2.png) | 四向换脚、另一侧迈步和收步 | [回执](30054-half2.png.generation.json) |

## 原生绘制和离线验证

| 怪物 | 待机 | 行走 | 触发 | 退场 / 哭 / 失败 |
| --- | --- | --- | --- | --- |
| 枫甲螳童 | [读回图](supplemental/66/stand-contact.png) | [读回图](supplemental/66/walk-contact.png) | [读回图](supplemental/66/trigger-contact.png) | [读回图](supplemental/66/die-contact.png) |
| 玉苔蛙童 | [读回图](52/stand-contact.png) | [读回图](52/walk-contact.png) | [读回图](52/trigger-contact.png) | [读回图](52/die-contact.png) |
| 青瓦檐灵 | [读回图](supplemental/53/stand-contact.png) | [读回图](supplemental/53/walk-contact.png) | [读回图](supplemental/53/trigger-contact.png) | [读回图](supplemental/53/die-contact.png) |

[装配清单](appearance-manifest.json)仅包含玉苔蛙童。 [绘制证据](render-evidence.json)保存三只怪物现有的原生帧索引、偏移、来源图格和槽位复用关系。 [离线回执](appearance-fixture-receipt.json)记录玉苔蛙童与战场 1609 既有角色外观的叠加安装、重复安装、静态读回和逐批字节还原。

## 枫甲螳童和青瓦檐灵补充装配

新增 12 条原生动作路径及 168 个非空帧位。1608 的六处枫甲螳童使用私有外观 66，1610 的四处青瓦檐灵使用私有外观 53。待机、四向行走、触发和三条共用退场路径保持 Role27 的原生帧窗、偏移与复帧顺序。青瓦檐灵退场的淡色残影向上移动，末四帧保持递减的透明度。隔离副本的叠装、读回、重装与字节级回退通过。指定客户端的三个角色共覆盖两组装配与三张探险图，实际对局节拍待实机验收。 [补充清单](supplemental/appearance-manifest.json) · [隔离回执](supplemental/appearance-fixture-receipt.json) · [指定客户端读回](supplemental/installation-receipt.json)

| 原画 | 实际生成回执 |
| --- | --- |
| [枫甲螳童触发](30048-trigger.png) | [提示词](30048-trigger-prompt.txt) · [内置图片工具回执](30048-trigger.png.generation.json) |
| [青瓦檐灵触发](30054-trigger.png) | [提示词](30054-trigger-prompt.txt) · [内置图片工具回执](30054-trigger.png.generation.json) |
| [青瓦檐灵退场](30054-retreat.png) | [提示词](30054-retreat-prompt.txt) · [内置图片工具回执](30054-retreat.png.generation.json) |

用 `agent-sprite-forge` 环境的 Python 执行 `python -B assets/creatures/spring-native-adventure-trio-role27-v1/prepare.py --supplemental --check` 可复验补充原画、原生帧窗与清单。
