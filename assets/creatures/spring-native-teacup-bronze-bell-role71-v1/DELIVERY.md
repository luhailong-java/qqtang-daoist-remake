# 青瓷盏灵与青铜铃精

1604 的 9 个青瓷盏灵（30008）绑定到 `player87.ini` 及 `cloth28701`。1605 的 10 个青铜铃精（30011）绑定到 `player88.ini` 及 `cloth28801`。两组沿用相同的原生画窗、帧偏移、颜色编码及重复帧位。分流只改动 19 条怪物记录的 `ImageID`，保留原角色 71 的银行和原关卡其余数据。 [精确分流清单](appearance-manifest.json) · [原生绑定与处理记录](manifest.json)

| 原画 | 对局用途 | 实际参考和生成回执 |
| --- | --- | --- |
| [青瓷盏灵四向动作母版](teacup-movement-master.png) | 保留青瓷开口、盏把、金边和竹匙的站立与四向踩步 | [生成回执](teacup-movement-master.png.generation.json) |
| [青瓷盏灵西向动作补画](teacup-opposite-left-master.png) | 西向相反脚跨步，读清盏把与竹匙 | [生成回执](teacup-opposite-left-master.png.generation.json) |
| [青瓷盏灵退场母版](teacup-effects-master.png) | 命中回闪、瓷片沿玉环散开和余片消隐 | [生成回执](teacup-effects-master.png.generation.json) |
| [青铜铃精四向动作母版](bell-movement-master.png) | 铃环、铜铃身、簧钮和木铃舌的站立与四向踩步 | [生成回执](bell-movement-master.png.generation.json) |
| [青铜铃精东向动作补画](bell-opposite-right-master.png) | 东向相反脚跨步 | [生成回执](bell-opposite-right-master.png.generation.json) |
| [青铜铃精西向动作补画](bell-opposite-left-master.png) | 西向相反脚跨步 | [生成回执](bell-opposite-left-master.png.generation.json) |
| [青铜铃精退场母版](bell-effects-master.png) | 暖金回闪、铜壳沿玉环散开和余片消隐 | [生成回执](bell-effects-master.png.generation.json) |

| 实体 | 原生银行 | 逐帧预览 |
| --- | --- | --- |
| 青瓷盏灵 | [站立 6 槽](teacup/native/cloth28701_stand.img) · [行走 24 槽](teacup/native/cloth28701_walk.img) · [退场 9 槽](teacup/native/cloth28701_die.img) | [原生接触图](teacup/native-contact.png) · [逐帧索引和裁切证据](teacup/render-evidence.json) |
| 青铜铃精 | [站立 6 槽](bell/native/cloth28801_stand.img) · [行走 24 槽](bell/native/cloth28801_walk.img) · [退场 9 槽](bell/native/cloth28801_die.img) | [原生接触图](bell/native-contact.png) · [逐帧索引和裁切证据](bell/render-evidence.json) |

每套含 38 个回解画面及一个原有的退场末尾空位。侧向尺寸按实际盏把与铃环调整，以保留原生不透明像素总量及落脚线。分流经过安装、重复安装和还原复验。原生对局中的步伐节奏和退场时长仍待观察。 [隔离回执](appearance-fixture-receipt.json) · [指定客户端读回](installation-receipt.json)
