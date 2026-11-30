# 旧人物UI依赖：18条实际替换闭环

本记录接续冻结的[替换前只读审计](CLASSICS_REMAINING_UI_DEPENDENCIES_20261130.md)，不改写其历史pending字段。原图精确SHA、替换选择、当前原生文件和实际安装回执逐条相符，18条均已替换：13宣传图、2默认资料GIF、3任务人像。

连同先前92条角色展示/头像/姓名，共110条经典人物相关UI路径、128帧已经进入指定下载目录。原生总路径仍为4604，因为替换的是现有目标；总非空帧仍6965。Client.exe不变，源package完整前缀保持。

[实际目录回读](native-client-installation-20261130-classic18.json) · [隔离安装/重复/双回读/恢复](native-ui-install-fixture-20261130-classic18.json) · [精确机器闭环](CLASSICS_UI_LEGACY_RESOLUTION_20261130.json)

参考图逐成图记录：[20角色UI](../assets/native-client-ui/classics-character-portraits-v1/REFERENCE_IMAGES.md)、[15宣传/默认头像](../assets/native-client-ui/classics-promotions-v1/REFERENCE_IMAGES.md)、[3任务UI](../assets/native-client-ui/classics-task-portraits-v1/REFERENCE_IMAGES.md)，均含实际绝对输入路径、用途及拼图全部原图。后两批仅复用已有经典母版做确定性UI归一化，新图像模型调用0次。

837基础UI直接旧playable母版依赖图没有再发现其他明确复用；结论仅限冻结审计范围。独立仪式NPC、17个extra NPC图标、动态页面和世界人物动作另列，不能称所有NPC已文学化、所有UI运行已验收或整款美术完成。未执行原客户端，未使用GUI代审。
