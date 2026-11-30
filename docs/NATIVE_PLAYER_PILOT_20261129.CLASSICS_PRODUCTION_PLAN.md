# 已采用的新方向：经典人物道家Q版

用户已确认“可以，不要我们原来的人物了，要这个”。采用批准的三英雄板及其关羽、林冲、孙悟空样貌；其余17人按同一方向继续制作，不再等待整名单单独批准。旧原创身份及旧赤砂/旧neutral4请求只保留历史，绝不作为新身份输入。此批准不等于动作、原生注册或客户端运行验收。

制作计划：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-production-plan-20261129\production-plan-v1.json`。20人安排为三国8、水浒6、西游6，男性13、女性7；名字是新美术映射，原INI/属性/玩法/可选组别未改。

|RoleID|新人物|原组别保持|精确绑定|
|---:|---|---|---:|
|9|宋江|normal|14/20|
|22|铁扇公主|normal|14/20|
|1|关羽|normal|16/22|
|2|貂蝉|normal|16/22|
|3|孙悟空|normal|16/22|
|4|赵云|normal|16/22|
|5|小乔|normal|16/22|
|6|唐僧|normal|16/22|
|7|武松|normal|16/22|
|8|孙尚香|normal|16/22|
|18|扈三娘|normal|16/22|
|19|女儿国王|normal|16/22|
|20|诸葛亮|normal|14/20|
|21|沙僧|normal|12/18|
|10|猪八戒|competitive_random_extra|2/8|
|11|鲁智深|competitive_random_extra|2/8|
|13|刘备|purple_diamond|14/20|
|14|孙二娘|purple_diamond|16/22|
|15|林冲|purple_diamond|22/22|
|16|张飞|purple_diamond|22/22|

消费者合并：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-production-plan-20261129\consumer-merge-map-v1.json`。head1/body1的19是总消费者，不是额外19。20槽所用stand/walk路径的全部109INI消费并集为21个RoleID，额外只有12；它只保留中性共享部件兼容，不虚构第21名可选英雄。另88个独立INI形态未被这次合并覆盖，不能称为已完成。

林冲优先作原生试点：Role15有完整22精确绑定、38源文件/437非空帧位，已实际打开新1536RGBA林冲母版及源四向/8层参考。f0右、f1背、f2左、f3前已由完整源合成实看确认。mouth11501实际是黑圆框眼镜，不是嘴或胡须；新林冲没有眼镜，完整眉眼/短髯在face，眼镜层须显式处理为无饰物，不拿未画透明占位冒充完成。

已批板约2头身不能说成天然等同源小躯干包络。四向身份图只看同一人物与视向，不能反切成8层或声称原生注册通过。真实部件按完整100坐标、原offset和原窗口重画，先检查整体叠放的脸/头发/帽、衣摆、手和靴；不逐帧bbox fit，不借源Alpha蒙皮。

部件职责按真实像素与每文件窗口决定：公共head/body/foot无个人脸发/毛/甲/道具；face为完整个人脸及须髯；Lin15冠发在hair；cloth、leg按真实范围承载衣靴。悟空Role3的cloth原窗到y81，可研究把虎裙和已批靴放在私有cloth，不能仅因无leg就断言必须裸足。1/3/6的npack_stand24与核心stand4的同步仍未知，也不能当任意武器挂点。

下一可执行批次：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-production-plan-20261129\first-batch-request-index-v1.json`。含林冲真实四向身份图、林冲face原生层测试、公共head和body测试，各附实际新母版与源注册参考，不调用IG。逐成图参考及所有源拼图成员绝对路径：`E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-production-plan-20261129\REFERENCE_IMAGES_FIRST_BATCH_20261129.md`。

头像、角色选择、大厅/队伍/房间、商城、资料、战斗小头像和结算名都须使用同一新映射；静态imageID与RoleID交叉表由UI工作线按实证制作。网页四个stringID/数值槽和原生20RoleID是不同命名空间，不能按“wukong”字面或sprite序号硬连。后续只改展示字段和资源，不改数值。

17张其余单人master的冻结请求均已交主窗口；它们只附实际批准板（女性另附team快照），未附的古画不登记为实际输入。猪八戒9齿、武松/扈三娘2刀、刘备2直剑等须返回后逐项实数检查，不默认通过。

该计划冻结时未调用IG。接续实际初始返回4张，局部真实修稿3张，合计7次builtin图像返回；原生导出0、运行激活0。三英雄样貌方向获批，整款美术仍未完成。


## 2026-11-30 局部注册修稿结果

face/head预先固定36×36、actor原点[32,27]，body固定28×16、原点[36,60]。12源帧完整RGBA均复制并逐字节回取相等，包含隐藏RGB；没有以源Alpha蒙皮。face/head返回1254×1254，body返回1659×948，后者精确7:4且中线为半像素，整图统一LANCZOS映射到56×32逻辑网格后等切，比例29.625在两轴相同，不各格四舍五入或bboxfit。3层12帧原窗外Alpha≥8均0、raw边界/半像素中线均0，窗外Alpha1–7保留报告。

实际打开原坐标叠层诊断：新头脸与小躯干间仍有3–4逻辑像素空行，须以后续衣领/发/衣靴等真实层设计解决；代码未填画或平移。混合源红发/旧衣/眼镜只是reference-only诊断，不符合批准林冲整体，未导出或安装。只有部件技术窗口通过，完整人物语义、连续动作与挂点未通过。根线程已要求此时暂停Lin新生图，接续15项经典宣传UI；嘴层眼镜待完整消费者验证，未擅自抑制。

[三张修稿实际逐图参考及源拼图全部原图绝对路径](../assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/REFERENCE_IMAGES_LOCAL_FIX_20261130.md) · [叠层语义读回](../assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/local-stack-diagnostics/semantic-readback-20261130.json)。本批遵守排除三国志11参考和项目的范围限制。
