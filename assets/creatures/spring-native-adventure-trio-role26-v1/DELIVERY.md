# 翠笋短卫、香囊绣怪和银杏扇灵

翠笋短卫（30047）绑定外观 63、布号 26301，覆盖 1608 的 6 个放置。香囊绣怪（30050）绑定外观 64、布号 26401，覆盖 1609 的 5 个放置。银杏扇灵（30053）绑定外观 65、布号 26501，覆盖 1610 的 6 个放置。三张关卡仅替换对应怪物的外观号，保留位置和行为。 [原生动作与绑定](appearance-manifest.json)

| 原画 | 游戏中用途 | 实际参考与工具回执 |
| --- | --- | --- |
| [翠笋短卫站走](30047-move.png) | 四向站姿、抬足和落足，保持层叠笋壳、根脚和手中木杵 | [回执](30047-move.png.generation.json) |
| [翠笋短卫惊觉](30047-trigger.png) | 停步张口、侧重心和短促眨眼 | [回执](30047-trigger.png.generation.json) |
| [翠笋短卫退场](30047-retreat.png) | 笋叶收拢，地面本体上方升起笋形浅玉余影 | [回执](30047-retreat.png.generation.json) |
| [香囊绣怪站走](30050-move.png) | 四向站姿与交替步态，保留绣纹、绳耳及右手木响器 | [回执](30050-move.png.generation.json) |
| [香囊绣怪惊觉](30050-trigger.png) | 绣眉抬起、珠眼变化和短促张口 | [回执](30050-trigger.png.generation.json) |
| [香囊绣怪退场](30050-retreat.png) | 本体原地收身，香囊形余影从头顶升起并渐淡 | [回执](30050-retreat.png.generation.json) |
| [银杏扇灵站走](30053-move.png) | 四向站姿、交替承重，保留银杏叶宽阔轮廓和木如意 | [回执](30053-move.png.generation.json) |
| [银杏扇灵惊觉](30053-trigger.png) | 叶冠轻颤，眼眉与小口响应 | [回执](30053-trigger.png.generation.json) |
| [银杏扇灵退场](30053-retreat.png) | 根足保持落地，浅金玉色银杏轮廓逐步升起并渐淡 | [回执](30053-retreat.png.generation.json) |

每只角色保留 4 个四向站姿、24 个走姿槽位、21 个惊觉槽位和 12 个退场槽位。`die`、`cry` 与 `lose` 沿用原生共用内容，在各自路径使用同一套原创退场帧。18 条原生动作路径共写入 255 个非空帧位。 [逐帧证据](render-evidence.json)

| 角色 | 站立 | 行走 | 惊觉 | 退场 |
| --- | --- | --- | --- | --- |
| 翠笋短卫 | [预览](63/stand-contact.png) | [预览](63/walk-contact.png) | [预览](63/trigger-contact.png) | [预览](63/die-contact.png) |
| 香囊绣怪 | [预览](64/stand-contact.png) | [预览](64/walk-contact.png) | [预览](64/trigger-contact.png) | [预览](64/die-contact.png) |
| 银杏扇灵 | [预览](65/stand-contact.png) | [预览](65/walk-contact.png) | [预览](65/trigger-contact.png) | [预览](65/die-contact.png) |

隔离夹具覆盖安装、重复安装、读取与还原。原生对局中的动作触发与播放节拍待复验。 [离线验证回执](appearance-fixture-receipt.json)
