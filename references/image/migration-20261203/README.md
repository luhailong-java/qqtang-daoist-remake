# 春节 v6 原始参考图迁移

2026-12-03 随项目迁移保存 v6 候选的两张原始附图。图片逐字节复制，原生成回执仍记录当时的绝对路径。新电脑用下表将历史路径解析到检出的项目目录，并以 SHA-256 核对。

| 历史实际输入路径 | 迁移副本 | 字节数 | SHA-256 |
| --- | --- | ---: | --- |
| `F:/work/image/designs/ranked-play-v2-ui-20261125/assets/approved-guild-reference.png` | [approved-guild-reference.png](approved-guild-reference.png) | 2,605,242 | `2caa42c76dd6177a8ba630a9ee82bdaa8b5f63002d1f8ccbaf8a452ff1481ae1` |
| `F:/work/image/q_daoist_scene_bg_2560x1080.png` | [q_daoist_scene_bg_2560x1080.png](q_daoist_scene_bg_2560x1080.png) | 5,214,970 | `55b777f5b463f9f53fb72d5b9006708fa6f9870a629edc874a6fc6b28536f495` |

两张图来自上游 Azure Repos 的 [image](https://luyuacpp.visualstudio.com/image/_git/image) 仓库，本机 F 盘的 `main` 检出为 `15b3c1954b76ca7e2f8679d3a2499488009c3b63`。该提交下两张源图的 Git blob 分别为 `aa7f12c6110390f1e3133b7b46538ef6cdb75867` 和 `d43c0de2213a11d39936ad30992ba59040204fda`。上游另存时可检出该提交，从表中 F 盘仓根之后的相对路径取图，再按 SHA-256 复核。

| v6 成图及实际回执 | 上表迁移图的作用 |
| --- | --- |
| [登录背景](../../../assets/ui/spring-festival-v6/login_bg_spring.png.generation.json)、[大厅与房间背景](../../../assets/ui/spring-festival-v6/lobby_room_bg_spring.png.generation.json) | 道家场景图提供环境色、山水及道观画法。 |
| [字标](../../../assets/ui/spring-festival-v6/logo_spring.png.generation.json)、[对战信息条](../../../assets/ui/spring-festival-v6/hud_bar_spring.png.generation.json)、[主按钮](../../../assets/ui/spring-festival-v6/primary_btn_spring.png.generation.json)、[座位卡](../../../assets/ui/spring-festival-v6/seat_card_spring.png.generation.json)、[窗框](../../../assets/ui/spring-festival-v6/window_frame_spring.png.generation.json) | 公会风格图提供玉石、描金与纸绢等 UI 材质和细节。 |
| [角色候选 1](../../../assets/ui/spring-festival-v6/portrait_role_1_spring.png.generation.json)、[角色候选 2](../../../assets/ui/spring-festival-v6/portrait_role_2_spring.png.generation.json)、[角色候选 3](../../../assets/ui/spring-festival-v6/portrait_role_3_spring.png.generation.json)、[角色候选 4](../../../assets/ui/spring-festival-v6/portrait_role_4_spring.png.generation.json) | 公会风格图提供 UI 头像的统一画法。角色身份输入另见各回执。 |

v6 同次请求引用的邮件与组队图已有本仓副本，分别见 [邮件界面](../current-20261127/01-mail-event.png) 与 [组队界面](../current-20261127/team-ui-v2.png)。
