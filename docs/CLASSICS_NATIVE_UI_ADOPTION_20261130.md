# 20位经典道家Q版：原生人物UI采用

本文保留首阶段92角色UI采用证据；随后18条宣传/默认头像/任务依赖已全部换入同一目录，最新进度见[实际替换闭环](CLASSICS_UI_LEGACY_RESOLUTION_20261130.md)。下面“尚未替换”段落是首阶段范围，不是最新剩余量。

用户批准三英雄预览的关羽、林冲、孙悟空样貌与共同画风，并授权将人物改为三国、水浒、西游道家Q版，排除《三国志11》游戏美术。本项目已完成20张独立透明母版（三国8、水浒6、西游6）；具体其他17位样貌及各原生派生未另行获得用户验收。[20位总览与逐图参考](CLASSICS_CHARACTER_DELIVERY_20261129.md)。

本阶段已把20角色的92条精确UI路径、110个非空帧换入`C:\Users\luyua\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched`。18角色各5条房间展示、头像、姓名、商城横条和商城姓名；Role10/11仅各1条有静态消费者证据的PVE头像。数字RoleID与源别名的关系来自固定ZIP；改作何经典人物属于作者安排，不能据此认定源人物身份。[源合同、全部角色分配与取景记录](NATIVE_CLASSICS_PORTRAITS_20261129.md)。

保留原DIMG头、声明画布、帧数、偏移、像素模式及所有非像素字节。整身展示使用完整1254RGBA画布等比适配，未裁兵器/足部；头像是明示裁口；灰色第二状态保留灰度表现，实际运行状态名未猜测。文字以已记录的本机字体生成，不分发字体文件。29×18槽的四字姓名用7px字形与显式6px字距，固定尺寸限制如实记录，不能等同于手游布局完成。

92条新图逐路径绑定旧自有文件SHA、固定源SHA及新文件SHA，只有该精确选择单允许覆盖占用路径；旧837项清单保持原样。最终分组为旧UI745、经典人物UI92，资源总数仍为4604，列出6968帧记录、6965非空帧、6969原声明位置。原package完整前缀和2373条无关索引保持，Client.exe未修改或启动。[精确替换选择](../assets/native-client-bundle/review-v1/classics-ui-selection-20261129.json)。

[独立原生检查](../assets/native-client-ui/classics-character-portraits-v1/independent-readback-all20-20261129.json)自行解析全部92源/新文件、110帧，非像素6760字节保持，18个灰态和全部参考记录通过。隔离副本实际安装、重复安装、两次完整解码及3497个物理文件恢复通过；实际目录4604资源逐文件/逐帧回读与副本package/idx SHA一致。[隔离回执](native-ui-install-fixture-20261130-classics.json) · [实际目录回读](native-client-installation-20261130-classics.json) · [既有文字/颜色/目录及Loading保持](native-ui-existing-layers-readback-20261130-classics.json)。未使用GUI或执行原程序。

浏览器四本地展示槽同步关羽、林冲、孙悟空、赵云，旧idle/run/trapped图不再回流，91项Node测试通过；玩法ID/数值未改变。原生覆盖选择6项正反例通过。[验证记录](CLASSICS_BROWSER_VALIDATION_20261129.json)。

此阶段尚未把13张宣传图和2张默认资料头像的旧人物全部替换；已定位其自有旧master依赖，正在另批处理。世界人物连续动作、装备分层、地图全态、怪物/特效、启动媒体、字体和音频也未全部完成。全部UI实际运行及整款终验仍待用户验证，不声称从该目录启动后的所有画面均已换完。

本地备份采用正常Git提交；仅有public origin，2026-11-30 GitHub连接器显示visibility=public、push=false，未核实任何可写私有备份远端。本阶段未Push，也不作为整款完成后的发布。
