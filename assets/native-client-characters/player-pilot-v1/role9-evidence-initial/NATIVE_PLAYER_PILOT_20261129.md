# 首个人物原生闭环：源证据准备

RoleID9对应本项目道童，完整自有母图：`E:\work\qqtang-daoist-remake\assets\characters\daoist-child.png`。映射与固定ZIP的实际player9.ini逐字段一致。
实际解析109份playerINI与player.py有界字面量注册；本源bank共36文件、350声明位置、349非空位置、240独立完整RGBA。
该阶段没有生成新画稿、没有导出候选native、没有执行源EXE/PYC/GUI，也没有修改客户端。
INI直接格式化名称与已有同stem动作bank分别记录。10902/10904/10905/10906精确命名未找到，但cloth10901_trigger/die/win/cry/lose/wait真实bank存在；缺少原生加载规则时不猜ID归一化或fallback。
实际player_z.ini的stand/walk按up/down/left/right各方向提供层z数值，完整值和原SHA已记录；player_z.cfg二进制伴随文件仅哈希，不猜其布局或原生比较器。
所有109INI的精确命名消费者列入source-evidence；共享head/body/foot不按道童身份整身重绘。_m、异常空格faint名字保留，加载分支未证实。
源canvas和raw offset原样保留。足根、挂点、层叠次序、原时序保持null；player.py的300参数不擅自解释为毫秒或fps。人物动作不得套用库存的逐帧A8 bbox居中fit。

| 源路径 | 声明/非空 | header方向数 | 精确名消费者RoleID | 状态 |
|---|---:|---:|---|---|
|object/body/body1_stand.img|4/4|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/body/body1_walk.img|24/24|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/cloth/cloth10901_cry.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_cry_m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_die.img|10/9|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_die_m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_faint _m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_faint.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_faint_m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_lose.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_lose_m.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_sit.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_slow.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_snow.img|2/2|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_stand.img|4/4|4|[9]|INI直接名|
|object/cloth/cloth10901_stand_m.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_trigger.img|23/23|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_trigger_m.img|23/23|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_wait.img|6/6|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_wait_m.img|6/6|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_walk.img|24/24|4|[9]|INI直接名|
|object/cloth/cloth10901_walk_m.img|24/24|4|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_win.img|3/3|1|[]|同stem候选/变体，加载未证|
|object/cloth/cloth10901_win_m.img|3/3|1|[]|同stem候选/变体，加载未证|
|object/face/face10901_stand.img|4/4|4|[9]|INI直接名|
|object/face/face10901_walk.img|24/24|4|[9]|INI直接名|
|object/foot/foot1_stand.img|4/4|4|[1, 2, 6, 8, 9, 12, 13, 19, 20, 21]|INI直接名|
|object/foot/foot1_walk.img|24/24|4|[1, 2, 6, 8, 9, 12, 13, 19, 20, 21]|INI直接名|
|object/hair/hair10901_stand.img|4/4|4|[9]|INI直接名|
|object/hair/hair10901_stand_m.img|4/4|4|[]|同stem候选/变体，加载未证|
|object/hair/hair10901_walk.img|24/24|4|[9]|INI直接名|
|object/hair/hair10901_walk_m.img|24/24|4|[]|同stem候选/变体，加载未证|
|object/head/head1_stand.img|4/4|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/head/head1_walk.img|24/24|4|[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]|INI直接名|
|object/leg/leg10901_stand.img|4/4|4|[9]|INI直接名|
|object/leg/leg10901_walk.img|24/24|4|[9]|INI直接名|

完整逐帧尺寸、mode、raw offset、编码/完整RGBA哈希、源PNG、参考接触表成员与109INI消费者：`assets/native-client-characters/player-pilot-v1/source-evidence.json`。
实际已看完完整4096母图与36页源接触表。完整350位置计划、逐文件共享约束、逐帧尺寸/offset/真RGBA别名与建议的逐图绝对参考路径：`assets/native-client-characters/player-pilot-v1/complete-phase-plan.json`。
下一阶段须实际看完整母图与全部源接触表，再将可证方向/动作相位、共享层和遮挡约束写入独立制作计划；未锁定的绑定会保留具体阻塞，不用重复静态姿势凑帧数。

