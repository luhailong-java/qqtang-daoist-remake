# 春节版原生房间和商城底图

「结伴灯廊」和「迎春衣阁」分别占用原生房间及商城的背景槽。场景填入面板外的环境，并以浅色纹理进入左侧大面板。原生控件继续使用玉绢版的边框、文字位置和布局，人物、货品和装备由客户端叠加。

## 结伴灯廊

成图 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/decoded/object__ui__bg__bg_room-00.png`。对应 `object/ui/bg/bg_room.img`。

| 实际参考图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/scenes/room/master-v1.png` | 直接用于窗棂、绢帘、花枝、暖木和灯笼背景。左侧席位区降低纹理对比度 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-frame.png` | 直接用于复现纸绢窗框和金边 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-title.png` | 直接用于房名、聊天和右侧深玉底纹 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/paper-grain.png` | 直接用于浅玉和纸绢内框、队伍色签和装备格 |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/jade-parchment-core-v1/decoded/object__ui__bg__bg_room-00.png` | 核对动态矩形、原文字与像素，并作为拼图左图 |

母图生成时实际附上 `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png`，参考暖纸、玉色、细金边，源图在 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。同时附上 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png`，用作同一世界的春节光照与配色参照。[母图图像输入](E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/scenes/room/submission-v1.json)

1:1 [房间对照拼图](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/contacts/room-before-after.png) 的全部成员为上表旧自有房间底图与本节新解码成图，顺序由左至右。

## 迎春衣阁

成图 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/decoded/object__ui__bg__bg_shop-00.png`。对应 `object/ui/bg/bg_shop.img`。

| 实际参考图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/scenes/shop/master-v1.png` | 直接用于衣阁背景，浅纸绢内浮现屏风、衣柜与灯笼，两侧保留花枝和玉栏 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-frame.png` | 直接用于复现货品、资料和道具箱的纸绢窗框 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-title.png` | 直接用于货币、名片底及数量文字的深玉底纹 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/paper-grain.png` | 直接用于名片展示区及 15 个道具箱格 |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/jade-parchment-core-v1/decoded/object__ui__bg__bg_shop-00.png` | 核对动态矩形、原文字与像素，并作为拼图左图 |

母图生成时实际附上 `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/mail-ui.png`，参考纸绢、金边和玉绿材质，源图在 `F:/work/image/designs/mail-ui-v1/01-mail-event.png`。同时附上 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png`，用作同一世界的春节手绘配色参照。[母图图像输入](E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/scenes/shop/submission-v1.json)

1:1 [商城对照拼图](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/contacts/shop-before-after.png) 的全部成员为上表旧自有商城底图与本节新解码成图，顺序由左至右。

## 静态结果

- 两条均为封包内 800 × 600、Mode 8 单帧，帧偏移 `[0, 0]`，整帧 Alpha 为 255。兼容性读取使用固化的封包和索引，原生非像素头 68 字节一致。冻结解码器和独立 BGRA 回读均得到同一 RGBA。
- 房间的深玉文字区、队伍签、装备格和其标题的测试内区逐像素一致。右侧资料面板因浅透明纸层露出新背景，测试内区的单通道最大差值为 2/255。商城的货币、名片和 15 个道具格测试内区逐像素一致。
- 左侧大面板坐标仍按现有玉绢版。局部背景纹理对应房间 `[13, 84, 500, 487]` 和商城 `[11, 41, 420, 581]`，相对于各面板加入纹理前，单通道最大差值分别为 20/255 和 19/255。坐标以左、上、右、下记录，右和下为开区间。
- `python -B scripts/build-native-spring-festival-room-shop.py --check` 可重复核验本地候选。动态控件叠放、各状态和画面验收仍待客户端确认。[逐图来源及拼图成员](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/reference-inputs.json) · [矩形和回读证据](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-room-shop-v1/verification.json)

2026-11-30，两条底图已写入用户下载目录。实际封包和索引分别与隔离副本同哈希，逐资源回读通过，Client.exe 保持原哈希。 [安装回执](native-client-installation-20261130-spring-room-shop.json) · [隔离安装与恢复回执](native-ui-install-fixture-20261130-spring-room-shop.json)
