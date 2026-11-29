# 首个人物原生闭环：源证据准备

RoleID16对应本项目赤砂，完整自有母图：`E:\work\qqtang-daoist-remake\assets\characters\motion-generated\roster-expansion\cinnabar-seal-keeper\master.png`。映射与固定ZIP的实际player16.ini逐字段一致。
实际解析109份playerINI与player.py有界字面量注册；本源bank共38文件、411声明位置、411非空位置、283独立完整RGBA。
源证据准备本身调用图像工具0次；主窗口当前有3次实际成功返回（未通过人物闭环验收）。没有导出候选native、没有执行源EXE/PYC/GUI，也没有修改客户端。
所选16的22条INI action+layer精确命名全部存在。Role9的6条未解名与已存在10901动作bank仅保留为历史对照，不拿猜测fallback阻塞16。
实际player_z.ini的stand/walk按up/down/left/right各方向提供层z数值，完整值和原SHA已记录；player_z.cfg二进制伴随文件仅哈希，不猜其布局或原生比较器。
所有109INI的精确命名消费者列入source-evidence；共享head/body/foot不按单一身份整身重绘。_m及实际存在的特殊命名均保留，加载分支未证实。
源canvas和raw offset原样保留。足根、挂点、层叠次序、原时序保持null；player.py的300参数不擅自解释为毫秒或fps。人物动作不得套用库存的逐帧A8 bbox居中fit。

统一100×100是完整制作/参考坐标，不改原native header。37个文件原header为100×100；cloth11601_sit原header54×74，原帧54×74、offset[25,20]，完整矩形[25,20,79,94]保留在共同100参考坐标内。

| 源路径 | 声明/非空 | header方向数 | 精确名消费者RoleID | 状态 |
|---|---:|---:|---|---|
|object/body/body1_stand.img|4/4|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/body/body1_walk.img|24/24|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/cap/cap11601_stand.img|4/4|4|[16]|INI直接名|
|object/cap/cap11601_stand_m.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/cap/cap11601_walk.img|24/24|4|[16]|INI直接名|
|object/cap/cap11601_walk_m.img|24/24|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_cry.img|4/4|1|[16]|INI直接名|
|object/cloth/cloth11601_cry_m.img|4/4|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_die.img|4/4|1|[16]|INI直接名|
|object/cloth/cloth11601_die_m.img|4/4|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_faint.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_faint_m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_lose.img|4/4|1|[16]|INI直接名|
|object/cloth/cloth11601_lose_m.img|4/4|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_sit.img|1/1|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_slow.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_stand.img|4/4|4|[16]|INI直接名|
|object/cloth/cloth11601_stand_m.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_trigger.img|23/23|1|[16]|INI直接名|
|object/cloth/cloth11601_trigger_m.img|23/23|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_wait.img|8/8|1|[16]|INI直接名|
|object/cloth/cloth11601_wait_m.img|8/8|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_walk.img|24/24|4|[16]|INI直接名|
|object/cloth/cloth11601_walk_m.img|24/24|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth11601_win.img|4/4|1|[16]|INI直接名|
|object/cloth/cloth11601_win_m.img|4/4|1|[]|同stem候选/变体，加载未证|
|object/face/face11601_stand.img|4/4|4|[16]|INI直接名|
|object/face/face11601_walk.img|24/24|4|[16]|INI直接名|
|object/foot/foot2_stand.img|4/4|4|[3, 4, 5, 7, 14, 15, 16, 18, 22]|INI直接名|
|object/foot/foot2_walk.img|24/24|4|[3, 4, 5, 7, 14, 15, 16, 18, 22]|INI直接名|
|object/hair/hair11601_stand.img|4/4|4|[16]|INI直接名|
|object/hair/hair11601_stand_m.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/hair/hair11601_walk.img|24/24|4|[16]|INI直接名|
|object/hair/hair11601_walk_m.img|24/24|4|[]|同stem候选/变体，加载未证|
|object/head/head1_stand.img|4/4|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/head/head1_walk.img|24/24|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/leg/leg11601_stand.img|4/4|4|[16]|INI直接名|
|object/leg/leg11601_walk.img|24/24|4|[16]|INI直接名|

完整逐帧尺寸、mode、raw offset、编码/完整RGBA哈希、源PNG、参考接触表成员与109INI消费者：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\role16\source-evidence.json`。
完整逐位置计划位于 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\role16\complete-phase-plan.json`；仅在完整母图及本轮源接触表实际查看并绑定SHA后生成此计划，准备请求不等于实际出图。
首批请求索引：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\role16\ready-generation-jobs-v1.json`；逐母图参考及拼图全部原图绝对路径：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\role16\REFERENCE_IMAGES_INITIAL_20261129.md`。
Role16完整源母图/38接触表和首批5注册指南均已实际查看。首批四向布局只校准身份/遮挡，不能直接当八个原生层；trigger按原23位置的11个真实注册姿势分三页绘制。实际工具请求和返回必须另存。
背向face含正眼是源数据事实，必须绘为可见数据并由专属hair+cap原生叠放完整掩蔽；不以擦脸或改z补救。共享裸head/body/foot保持中性。

