# 《灵葫大作战》春节界面制作与验收

春节界面继续使用玉绿、暖纸绢和朱砂。新增「百灯会」用于频道公告与大厅，「结伴灯廊」用于房间，「迎春衣阁」用于商城试穿。共用主按钮采用玉绿云纽，次按钮采用梅花米绢。对战触控用了新的方向键底、糖泡、铜针和暂停画稿。结算由现有胜负数据选用三幅春节徽章。按钮和页签沿用游戏已有的悬停、按下、焦点、选中和可用状态。文案、队色、读秒、图标用途与触控动作保持运行数据驱动。 [三张场景的实际参考](../assets/ui/spring-festival-v2/scenes/REFERENCE_IMAGES.md) · [共用控件逐图参考](../assets/ui/spring-festival-v2/controls/REFERENCE_IMAGES.md) · [对战触控逐图参考](../assets/ui/spring-festival-v2/hud/REFERENCE_IMAGES.md) · [结算徽章逐图参考](../assets/ui/spring-festival-v2/results/REFERENCE_IMAGES.md)

大厅空列表使用灯笼纸架，开放等待席用软坐垫，关闭席用玉铜锁，AI 陪练标签用机关灵。四张切片按现有状态字段调用，角色槽中的经典人物和席位操作沿用原逻辑。 [房间状态逐图参考](../assets/ui/spring-festival-v2/room-states/REFERENCE_IMAGES.md)

下载目录已换入区域选择面板、房间和商城底图。区域选择采用纸绢、深玉名单底和春节挂饰。房间与商城沿用玉绢控件位置，并加入「结伴灯廊」和「迎春衣阁」。三处都完成了静态回读，实际控件叠放与交互仍待实机验收。 [区域选择参考](NATIVE_SPRING_FESTIVAL_SERVER_PICKER_20261130.md) · [房间和商城参考](NATIVE_SPRING_FESTIVAL_ROOM_SHOP_20261130.md) · [安装回执](native-client-installation-20261130-spring-room-shop.json)

第三批接入 7 张新画稿。红队、计时、蓝队各用一张可拉伸底板，文字和数值实时显示。短输入框与下拉框使用同一张纸绢底图，焦点显示玉绿描边、错误显示朱砂描边、禁用显示虚线边。弹窗换朱砂关闭图，并保留现有键盘操作和 44 像素可点击区。角色资料与大厅角色展示采用春节山水台，对战记录用玉绢战绩簿空态和既有胜平负徽章。浏览器真实显示与手机视口仍待验。 [第三批逐图参考](../assets/ui/spring-festival-v3/REFERENCE_IMAGES.md)

关羽、林冲、孙悟空沿用用户确认的三人图和各自已采用的透明立绘作为实际图像输入，新增三张独立透明头肩像。新图用于登录选角、房间选角、顶部身份及对局名单。全身位置继续用已采用立绘。三张新头像待用户审看，赵云继续使用现有立绘缩略图。 [关羽参考](../assets/characters/classics-profile-v1/guan-yu/REFERENCE_IMAGES.md) · [林冲参考](../assets/characters/classics-profile-v1/lin-chong/REFERENCE_IMAGES.md) · [孙悟空参考](../assets/characters/classics-profile-v1/sun-wukong/REFERENCE_IMAGES.md)

第三批另将朱砂通用关闭按钮的四帧换入客户端下载目录，按原生清单回读。 [四帧逐图参考](NATIVE_SPRING_FESTIVAL_DIALOG_CLOSE_20261130.md) · [当前原生回执](native-client-installation-20261130-spring-dialog.json)

第四批独立版重新组织了登录、大厅、房间和对局。新增就绪、对局中、满员三种状态图，以及春灯道场固定和可毁的两种障碍。 [原生与独立版差异、第四批逐图参考](SPRING_FESTIVAL_VISUAL_SEPARATION_20261130.md)

12 月 2 日，独立版补齐共用春节弹窗框，四位当前角色已各接入四向站姿，探险灯怪和爆焰、护体环已接入。 [本批验收、未完成项与逐图参考](SPRING_FESTIVAL_BATTLE_ART_20261202.md)

同日继续接入四位角色的 16 张方向跑姿，并绘制设置音量、退出确认和全局反馈的春节画稿。 [本批运行范围与逐图参考](SPRING_FESTIVAL_RUN_AND_SETTINGS_20261202.md)

12 月 3 日，独立版四位角色各有一张春节困泡状态图，暂停区分房主与队友两张玉牌，第四位角色赵云已接入专用头像。 [新图、接入位置和逐图参考](SPRING_FESTIVAL_TRAPPED_AND_PAUSE_20261203.md)

同日为四位角色的每个方向补绘第二步跑姿，连走时播放两张画面，停步恢复站姿。 [交替预览、逐图参考与待验范围](SPRING_FESTIVAL_STRIDE_PAIRS_20261203.md)

12 月 4 日，四位角色各接入一张近正面受击图，对局增加受击、获救和返场特效，成员名单接入五种春节状态标识。 [12 张新图与逐图参考](SPRING_FESTIVAL_PLAYER_EVENTS_20261204.md)

随后按美术分工，四位角色各交付四个方向的受击单帧和可复验四格图。单帧属于资源交付，接入由 Unity 项目负责。 [透明素材、坐标和实际参考](../assets/characters/classics-hurt-directions-v1/README.md)

四位角色另交付胜利与落败各两张正面关键姿态、四格图和预览。交付保留透明母图、脚底锚点、切片坐标及逐图实际参考。 [胜负姿态资源](../assets/characters/classics-result-poses-v1/README.md)

新一批离线交付春节灯桥启动底图、加载进度控件、复选框与纵向滚动条。启动底图提供 4:3、16:9 和 20:9 横屏比例，复选框和拖柄保留各自状态图。底图、标题和进度可分层叠放。 [启动和共用控件资源](../assets/ui/spring-festival-entry-controls-v1/README.md)

已离线交付联网三态、四位角色的出泡动作、团子灯灵步行和受击、水岸莲灯石墩四态与通用碎泡特效。 [35 张导出、坐标与逐图实际参考](SPRING_FESTIVAL_STATES_20261204.md)

随后补齐四位角色的入泡和困中循环，另交付房间席位三态、水岸荷叶四态和盘龙铜灯兽步行。四位角色都能离线预览从站姿、入泡、困中、出泡到恢复站姿的全过程。 [27 张新导出与完整困泡动作](SPRING_FESTIVAL_CAPTURE_20261204.md)

又补齐四位角色正背向的 16 张跑步腾空过渡，并交付地图预览三态、雪地青铜火盆四态和盘龙铜灯兽受击四帧。 [27 张资源、图集与逐图参考](SPRING_FESTIVAL_STRIDE_AND_MAP_STATES_20261204.md)

横向腾空帧随后补齐。四位常用角色现在均有每方向四相跑步循环的离线资源。 [横向 16 张和四向总览](SPRING_FESTIVAL_FOUR_DIRECTION_RUN_20261204.md)

四位角色再补齐 16 张四向受击恢复帧及握点，并完成邀约双态、沙场风铃石标四态与盘龙铜灯兽近身撞击。 [26 张新资源和逐图参考](SPRING_FESTIVAL_RECOVERY_AND_ENCOUNTERS_20261204.md)

四位角色各补一张胜利和一张落败中间姿态，共 8 张正面帧。旧首尾帧与新中间帧可用随组动图对照。 [胜负三相资源和逐图参考](SPRING_FESTIVAL_RESULT_TRANSITIONS_20261204.md)

后续交付诸葛亮四向站姿、衣坊试穿双态、巡岁桃符灯四相、铜灯兽败退四帧和天降糖泡落点四帧。 [18 张资源和逐图参考](SPRING_FESTIVAL_WARDROBE_AND_MAP_MOTION_20261204.md)

四位常用角色各补四向对局淘汰收势，合计 16 张末帧。 [淘汰姿态和逐图参考](SPRING_FESTIVAL_ELIMINATED_DIRECTIONS_20261204.md)

12 月 5 日，四位常用角色已各补东、北、西、南的失力屈膝中间帧，形成 16 条三相离场预览。春节声音开关补齐开启和静音画稿。 [18 张新资源与逐图参考](SPRING_FESTIVAL_ELIMINATION_AND_SOUND_20261205.md)

随后交付诸葛亮四向跑步两相、矿洞与镇街的镇山力印三态、团子灯灵离场和玉护体环破碎。 [19 张资源、预览与逐图参考](SPRING_FESTIVAL_HERO_AND_ENCOUNTERS_20261205.md)

探险三道波次各新增一枚春节徽章，第一、二波用团子灯灵剪影，首领波用盘龙铜灯兽。 [徽章和逐图参考](SPRING_FESTIVAL_ADVENTURE_WAVE_BADGES_20261205.md)

诸葛亮各方向补两张跑步腾空，原着地帧和新腾空帧交插成四相循环。 [8 张新帧与逐图参考](SPRING_FESTIVAL_ZHUGE_LIANG_AIR_STRIDE_20261205.md)

续补诸葛亮四向放泡、房间切队、绛芽镇石四态、团子灯灵轻撞和踢糖泡四向尾迹。 [19 张资源、预览和逐图参考](SPRING_FESTIVAL_BUBBLES_AND_ROOM_20261205.md)

12 月 5 日，关羽、林冲、孙悟空、赵云各补四向放泡关键帧，共 16 张。附原站姿对比、逐图参考和各向单次回放。 [四位常用角色放泡](SPRING_FESTIVAL_STARTER_BUBBLE_PLACE_20261205.md)

同时汇总四位常用角色与诸葛亮的四向跑步和放泡，以及四位常用角色的四向受击恢复和淘汰，共 72 条离线时间轴、236 个帧位。每条保留来源、每帧时长和地轴。 [时间轴、清单与回放命令](../assets/characters/classics-battle-motion-timelines-v1/README.md)

春灯道场的朱砂礼匣新增开裂、倒塌、残片三帧，对应原有箱子破坏事件，附 32、48、64 像素场景对照。画面、正式节拍与实际场景验收仍待记录。 [礼匣回放、规格与逐图参考](../assets/maps/spring-festival-gift-crate-break-v1/README.md)

12 月 6 日为大厅、房间与玩法筛选补画六枚春节玩法徽章。普通竞技、比武、抢包山、热血足球、推箱子与合作探险各有独立剪影，附 16、24、32 像素深浅底检查。 [六枚徽章、图集及逐图实际参考](../assets/ui/spring-mode-badges-v1/README.md)

12 月 6 日补齐诸葛亮正面入泡、泡中左右挣动和出泡共八帧，另绘胜利收扇见礼及落败低首共六帧。将这五条正面片段与已有四向受击复原并入总时间轴，共新增 9 条、35 个帧位。 [困泡与获救](../assets/characters/classics-zhuge-liang-bubble-motion-v1/README.md) · [胜负动作](../assets/characters/classics-zhuge-liang-result-motion-v1/README.md) · [总时间轴](../assets/characters/classics-battle-motion-timelines-v1/README.md)

春灯道场合作探险第三波补齐盘龙铜灯兽落爪、立身、昂首和收势四帧，附实际道场底图上的 64、84 像素对照。 [首领登场、逐图参考与回放](../assets/creatures/spring-festival-boss-arrival-v1/README.md)

房主离席并由另一位真人接任时，可播放三张新的春节云印提示帧，再落到已有房主标记。附 36 像素房间叠层与减少动态效果的静态帧。 [房主交接预览与实际参考](../assets/ui/spring-room-host-handoff-v1/README.md)

独立预览已接入 22 个实际运行美术文件，覆盖玩法、队伍和成员状态、地图预览、连接、声音与结算徽章。原生原创启动影片已安装到用户下载目录并静态回读。 [独立包装配与原生安装范围](SPRING_FESTIVAL_RUNTIME_ART_20261206.md)

用户下载目录另完成四张教程地图缩略图和野外朱红五芒印的原生装配。联合静态读回为 4,609 项图形资源、6,973 个非空帧位。 [装配和源地图证据](SPRING_FESTIVAL_NATIVE_TUTORIAL_AND_SEAL_20261206.md)

原生字库补出 12 像素黑白位图候选，按固定 GFX 的 GBK 字格与字宽构建。21,965 个已有标准映射的字形槽位带像素，20 个私用码位仍需语义核对。候选用于离线审看，原生装配及显示待验。 [码位、许可与 1× 预览](../assets/native-client-ui/spring-gbk12-font-v1/README.md)

## 整款美术状态

| 范围 | 已有验收或交付 | 待制作或待审核 |
| --- | --- | --- |
| 角色身份与造型 | 关羽、林冲、孙悟空三人样貌和共同画风获用户确认。已有 20 位经典人物透明母版，四位在独立预览各有头肩像、四向站姿、四向双帧跑姿、一张困泡图和一张近正面受击图。离线另有 16 张四向受击、16 张恢复、16 张正面胜负首尾帧及 8 张中间帧、16 张入泡及困中循环、16 张出泡和 32 张四向跑步腾空帧。 | 头像、站姿、四向跑步、困泡、受击和恢复、胜负等导出及其余角色造型待审。其他角色的头像、方向动作与结算动作，以及剩余挂点和特效仍需完成。 |
| 装扮与道具 | 珍藏篮、玉环、桂灯童的 8 张修复帧获用户确认画面。原生已有逐路径装扮图标与部分世界帧。 | 上述帧时序、挂点待验。其它装扮的连续动作、动态挂件和绯耳灵候选继续补齐或送审。 |
| 独立界面 | 已收录登录、百灯会、房间、试穿、共享按钮、对战触控、三种结算，以及比分计时、短表单、弹窗关闭、资料背景、战绩、房间状态、音量、退出确认、全局提示和房主与队友两种暂停。另有启动、加载、复选框、滚动条、连接、房间席位、地图预览与新邀约状态离线交付。 | 本批画稿、额外弹窗、其他共用控件状态和长文本图件仍待制作或审核。所有页面还需桌面与触屏视觉验收。 |
| 原生界面 | 1,005 条独立非库存 UI 图像路径已静态覆盖，110 条经典人物相关 UI 已换新。 | 动态页面、启动表面、内置字体与其余媒体需继续制作和实机核对。静态可回读不代表登录后所有界面已经覆盖。 |
| 地图、物件和特效 | 独立包的「春灯道场」有自有布局、春节地面、障碍、两种灯怪站姿、云焰与玉护体环。另有团子灯灵与铜灯兽的步行和受击、铜灯兽近身撞击、水岸莲灯、荷叶、雪地火盆与沙地石标各四态、通用碎泡特效。原生覆盖账已有 320 条地图图像及 73 条世界图像。 | 新交付的画面待审。其余地图全态、其他怪物连续动作、NPC、物件与其余特效仍待补。 |
| 音频与设备 | 独立包已用 21 个自制音频。 | 89 条原生音频以及手游设备视口、画面和输入验收仍待交付。 |

[三人样貌批准范围](CHARACTER_DIRECTION_CLASSICS_20261129.md) · [20位母版及参考](CLASSICS_CHARACTER_DELIVERY_20261129.md) · [八张修复帧验收](art-review-20261111/user-approval-20261112.json) · [原生逐路径覆盖](native-art-coverage-20261129.md) · [独立包运行范围](INDEPENDENT_BUILD_SCOPE.md)
