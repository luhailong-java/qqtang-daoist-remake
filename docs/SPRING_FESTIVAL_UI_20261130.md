# 《灵葫大作战》春节界面制作与验收

春节界面继续使用玉绿、暖纸绢和朱砂。新增「百灯会」用于频道公告与大厅，「结伴灯廊」用于房间，「迎春衣阁」用于商城试穿。共用主按钮采用玉绿云纽，次按钮采用梅花米绢。对战触控用了新的方向键底、糖泡、铜针和暂停画稿。结算由现有胜负数据选用三幅春节徽章。按钮和页签沿用游戏已有的悬停、按下、焦点、选中和可用状态。文案、队色、读秒、图标用途与触控动作保持运行数据驱动。 [三张场景的实际参考](../assets/ui/spring-festival-v2/scenes/REFERENCE_IMAGES.md) · [共用控件逐图参考](../assets/ui/spring-festival-v2/controls/REFERENCE_IMAGES.md) · [对战触控逐图参考](../assets/ui/spring-festival-v2/hud/REFERENCE_IMAGES.md) · [结算徽章逐图参考](../assets/ui/spring-festival-v2/results/REFERENCE_IMAGES.md)

大厅空列表使用灯笼纸架，开放等待席用软坐垫，关闭席用玉铜锁，AI 陪练标签用机关灵。四张切片按现有状态字段调用，角色槽中的经典人物和席位操作沿用原逻辑。 [房间状态逐图参考](../assets/ui/spring-festival-v2/room-states/REFERENCE_IMAGES.md)

下载目录已换入区域选择面板、房间和商城底图。区域选择采用纸绢、深玉名单底和春节挂饰。房间与商城沿用玉绢控件位置，并加入「结伴灯廊」和「迎春衣阁」。三处都完成了静态回读，实际控件叠放与交互仍待实机验收。 [区域选择参考](NATIVE_SPRING_FESTIVAL_SERVER_PICKER_20261130.md) · [房间和商城参考](NATIVE_SPRING_FESTIVAL_ROOM_SHOP_20261130.md) · [安装回执](native-client-installation-20261130-spring-room-shop.json)

第三批接入 7 张新画稿。红队、计时、蓝队各用一张可拉伸底板，文字和数值实时显示。短输入框与下拉框使用同一张纸绢底图，焦点显示玉绿描边、错误显示朱砂描边、禁用显示虚线边。弹窗换朱砂关闭图，并保留现有键盘操作和 44 像素可点击区。角色资料与大厅角色展示采用春节山水台，对战记录用玉绢战绩簿空态和既有胜平负徽章。浏览器真实显示与手机视口仍待验。 [第三批逐图参考](../assets/ui/spring-festival-v3/REFERENCE_IMAGES.md)

关羽、林冲、孙悟空沿用用户确认的三人图和各自已采用的透明立绘作为实际图像输入，新增三张独立透明头肩像。新图用于登录选角、房间选角、顶部身份及对局名单。全身位置继续用已采用立绘。三张新头像待用户审看，赵云继续使用现有立绘缩略图。 [关羽参考](../assets/characters/classics-profile-v1/guan-yu/REFERENCE_IMAGES.md) · [林冲参考](../assets/characters/classics-profile-v1/lin-chong/REFERENCE_IMAGES.md) · [孙悟空参考](../assets/characters/classics-profile-v1/sun-wukong/REFERENCE_IMAGES.md)

第三批另将朱砂通用关闭按钮的四帧换入客户端下载目录，按原生清单回读。 [四帧逐图参考](NATIVE_SPRING_FESTIVAL_DIALOG_CLOSE_20261130.md) · [当前原生回执](native-client-installation-20261130-spring-dialog.json)

第四批独立版重新组织了登录、大厅、房间和对局。新增就绪、对局中、满员三种状态图，以及春灯道场固定和可毁的两种障碍。 [原生与独立版差异、第四批逐图参考](SPRING_FESTIVAL_VISUAL_SEPARATION_20261130.md)

## 整款美术状态

| 范围 | 已有验收或交付 | 待制作或待审核 |
| --- | --- | --- |
| 角色身份与造型 | 关羽、林冲、孙悟空三人样貌和共同画风获用户确认。已有 20 位经典人物透明母版，四位在独立预览采用静态图，前三位已有新头肩像。 | 三张新头像及其余角色造型待审。剩余专用头像、四向、连续动作、困泡、动作挂点与对应特效仍需完成。 |
| 装扮与道具 | 珍藏篮、玉环、桂灯童的 8 张修复帧获用户确认画面。原生已有逐路径装扮图标与部分世界帧。 | 上述帧时序、挂点待验。其它装扮的连续动作、动态挂件和绯耳灵候选继续补齐或送审。 |
| 独立界面 | 已收录登录、百灯会、房间、试穿、共享按钮、对战触控、三种结算，以及比分计时、短表单、弹窗关闭、资料背景、战绩与房间状态。 | 长文本表单、额外弹窗状态仍需专用春节图件。所有页面还需桌面与触屏视觉验收。 |
| 原生界面 | 1,005 条独立非库存 UI 图像路径已静态覆盖，110 条经典人物相关 UI 已换新。 | 动态页面、启动表面、内置字体与其余媒体需继续制作和实机核对。静态可回读不代表登录后所有界面已经覆盖。 |
| 地图、物件和特效 | 独立包的「春灯道场」有自有固定布局和春节地面。原生覆盖账已有 320 条地图图像及 73 条世界图像。 | 其余地图全态、人物世界动作、NPC、怪物、物件与特效仍待补。 |
| 音频与设备 | 独立包已用 21 个自制音频。 | 89 条原生音频以及手游设备视口、画面和输入验收仍待交付。 |

[三人样貌批准范围](CHARACTER_DIRECTION_CLASSICS_20261129.md) · [20位母版及参考](CLASSICS_CHARACTER_DELIVERY_20261129.md) · [八张修复帧验收](art-review-20261111/user-approval-20261112.json) · [原生逐路径覆盖](native-art-coverage-20261129.md) · [独立包运行范围](INDEPENDENT_BUILD_SCOPE.md)
