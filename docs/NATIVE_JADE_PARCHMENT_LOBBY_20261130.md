# 频道与选房的玉绢底图

频道和选房两张 800×600 的自有底图改用《灵葫大作战》的新玉绢画稿。公告与小区标题采用雕花玉牌，原先被纵向拉长的绿纹换成等比取样的细玉纹。外围纸绢用暖金边和柔和纸纹定层，自有仙境底景降低饱和度，避免景物抢过文字。

频道的浅色动态字仍落在均匀深玉上。选房列表的原行高、侧栏与状态条留白沿用。抽样范围内以现有浅字色 `#fffaec` 核出的最低对比度为 7.824:1 和 5.018:1，两幅均通过本批 4.5:1 的静态最低值。未进行实际运行画面检查。

| 精确资源路径 | 可查看对照 |
| --- | --- |
| `object/ui/bg/bg_selSect.img` | [浅底对照](../assets/native-client-ui/jade-parchment-lobby-v1/contacts/bg_selSect-light.png) · [深底对照](../assets/native-client-ui/jade-parchment-lobby-v1/contacts/bg_selSect-dark.png) |
| `object/ui/bg/bg_selRoom.img` | [浅底对照](../assets/native-client-ui/jade-parchment-lobby-v1/contacts/bg_selRoom-light.png) · [深底对照](../assets/native-client-ui/jade-parchment-lobby-v1/contacts/bg_selRoom-dark.png) |

两张图各一帧，像素模式为 DIMG8，偏移为 `[0, 0]`。提取时校验固定归档及资源索引。写回时守住全部 68 字节非像素头，另以独立 BGRA 解码逐像素对照设计图与导出图。两张输出均为全画布不透明图。美术采用项目自有画稿的九切、纹理调整与文字排版，本批新生图调用 0 次。参考所用实际路径与各对照图成员见下方清单。[逐图参考](../assets/native-client-ui/jade-parchment-lobby-v1/REFERENCE_IMAGES.md) · [独立回读](../assets/native-client-ui/jade-parchment-lobby-v1/independent-readback.json)

本目录交付两张待集成候选，静态检查和四张对照图核对已完成。客户端安装、启动画面和用户视觉验收由交付方继续确认。
