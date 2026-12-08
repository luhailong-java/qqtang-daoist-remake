# 玉白泳圈、山灵衣、紫绒巾和冰叶甲

[透明母图](master.png)按行分款，按列绘制东、北、南面。西向沿用原生侧向镜像关系。四张实际上传的商城原画和输出哈希记录在 [生成回执](generation.json)，每张切片及其位置记录在 [切片清单](cel-evidence.json)。

| 商品 | 实际参考 | 原画切片 | 原生分件与预览 |
| --- | --- | --- | --- |
| 1249 玉白天鹅泳圈 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-036.png) | [东](views/1249/east.png) · [北](views/1249/north.png) · [南](views/1249/south.png) | [侧向白羽浮圈](panels/1249/east.png) · [背向圈体](panels/1249/north.png) · [正向天鹅首](panels/1249/south.png) · [站立](1249/stand-contact.png) · [行走](1249/walk-contact.png) |
| 2511 麦杏山灵衣 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-158.png) | [东](views/2511/east.png) · [北](views/2511/north.png) · [南](views/2511/south.png) | [侧向两瓣叶尾](panels/2511/east.png) · [背向软甲](panels/2511/north.png) · [正向叶腹](panels/2511/south.png) · [站立](2511/stand-contact.png) · [行走](2511/walk-contact.png) |
| 4349 紫绒暖围巾 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-295.png) | [东](views/4349/east.png) · [北](views/4349/north.png) · [南](views/4349/south.png) | [侧向横绢](panels/4349/east.png) · [背向挂绳](panels/4349/north.png) · [正向朱砂结](panels/4349/south.png) · [站立](4349/stand-contact.png) · [行走](4349/walk-contact.png) |
| 4350 冰叶护身甲 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-296.png) | [侧向冰羽肩甲](views/4350/east.png) · [后片青玉短带](views/4350/north.png) · [金边护胸](views/4350/south.png) | [站立](4350/stand-contact.png) · [行走](4350/walk-contact.png) |

分件绘制保留浮圈开口、叶尾与衣身间的变化和围巾的横向空间。[分件清单](panel-evidence.json)记录每张输出。八条原生动作路径均通过隔离安装、重复应用、逐帧读取和恢复。[原生清单](manifest.json) · [隔离回执](fixture-receipt.json)
