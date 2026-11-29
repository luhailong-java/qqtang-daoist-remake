# cap余量库存原生候选

固定ZIP原447条cap库存路径，明确排除旧inventory-v1的42条，本批405资源、405完整非空单帧、405类独立源RGBA与405类独立自有原生RGBA；没有真别名可少画。366个65536/mode3与39个65537/mode8，itemId/category/resourceNumber及installed_files均从实际ZIP原索引核验。

17个源分组为16×24+21件；每组明确选择一张真实宿主母图，必要时采用真实编辑返回。初次图和修稿的逐次调用证据分别保留，不把选中母图数当作所有实际调用数。每件保留帽/冠/面罩/头套/发型的类型、方向和完整组件，有逐源观察与独立原创道家设计，不用一顶通用冠填充405资源。真实prompt、提交、返回记录和实际附件PNG逐项核验，宿主未披露的实际model/quality保持null。最初8张真实历史如实保留旧仓库附件；后续显式ref-revision与新修稿使用current-20261127快照，来源JSON逐字节追溯用户F盘原路径，不倒填旧历史。参考清单逐成图列出实际绝对路径、用途和源拼图包含的原图。

可见ownership阈值固定8：内部切界优先48px透明走廊，最低仅允许至少3px实际空走廊；raw每侧24px或格间48px不足逐格逐cut保留WARN。任何外母图可见触边都会拦截，不继承npack特定PNG例外。完整raw格保留全部RGBA与Alpha1–7样本，无mask paste四边添加24px Alpha0 canvas，裁回逐RGBA相同；整母图重拼逐RGBA相同。不抠色、不删组件、不选最大组件、不抬阈值。mother-alpha-distribution保存256档真实Alpha分布，minAlpha0不被当作全底透明证明。

只对完整静态库存主体做等比居中fit。405个磁盘原生IMG及405个磁盘decoded PNG实际回读比较；容器大小、mode、帧顺序、raw offset和全部非像素字节保留，完整metadata仅容器及像素哈希改变。--check重放所有来源、真实记录、裁切、缩放、编码、预览与磁盘回读，仅读取比较、不写文件。

17页source/own浅底/own深底原生对照供候选检查。仅库存图标，不代表人物世界动作；视觉接受、原时序、运行及整款完成仍为false。本批不改实际客户端、统一包或Git。

[逐成图实际参考图](REFERENCE_IMAGES.md) · [原生导出状态](native-export-status-20261127.json)
