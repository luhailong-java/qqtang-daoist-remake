# 原生水域与田野图元

水纹石 5002 沿用项目原创潮纹琉璃，补上出现裂缝、晶石崩开、潮纹碎片分离及落地余片四相。作用范围为 25 张图的 1,332 处摆放。 [原生预览](water-seal/native-contact.png) · [逐相导出](water-seal/manifest.json) · [原生规格](water-seal/source-geometry.json)

田野常青树 6008 采用项目原创半垂玉叶树，覆盖 26 张图的 897 处摆放。关卡注册表继承不可破坏的 `LifeTime=-1`，保留源包中同名三相备用爆毁资源。 [原生预览](field-tree/native-contact.png) · [画面与用途](field-tree/manifest.json) · [地图与注册表取证](field-tree/source-geometry.json)

田野玉砖 6002 采用项目已有金边纹饰，补上裂开、玉片崩裂、碎石堆落定三相，作用范围为 27 张图的 1,134 处摆放。末相在原生 44 × 60 画框内重新对齐两组由模型绘制的金色碎屑。 [原生预览](field-jade/native-contact.png) · [逐相导出](field-jade/manifest.json) · [原生规格](field-jade/source-geometry.json)

| 图片 | 实际用途和来源 |
| --- | --- |
| [水纹石站姿](../water/pieces/5002-water-v2-crop.png) | 已有原创站姿，导出 [45 × 54 原生站立帧](water-seal/stand-00.png)，也实传为爆毁造型参考 |
| [项目爆毁参考](../spring-native-tutorial-desert-completion-v1/native-preview.png) | 实传参考透明轮廓、碎裂层级和小尺寸可读性 |
| [水纹石爆毁原画](water-seal/break-master.png) | 实际生成的水纹石四相 [出裂](water-seal/die-00.png)、[开晶](water-seal/die-01.png)、[瓦解](water-seal/die-02.png)、[余片](water-seal/die-03.png)。 [提示词](water-seal/break-prompt.txt) · [实传文件路径及生成回执](water-seal/break-master.png.generation.json) |
| [常青树站姿](../field/pieces/6008-field-v1.png) | 已有原创站姿，导出 [51 × 63 原生站立帧](field-tree/stand-00.png) |
| [田野玉砖站姿](../field/pieces/6002-field-v1.png) | 已有原创站姿，导出 [44 × 57 原生站立帧](field-jade/stand-00.png)，并实传为造型参考 |
| [田野玉砖爆毁原画](field-jade/break-master.png) | 实际生成 [裂开](field-jade/die-00.png)、[玉片崩裂](field-jade/die-01.png) 及末相草稿。 [提示词](field-jade/break-prompt.txt) · [实传文件路径及生成回执](field-jade/break-master.png.generation.json) |
| [田野玉砖末相中间参考](field-jade/break-phase-02.png) | 第一次单相纠正，随后实传为末相覆盖密度纠正的构图参考。 [生成回执](field-jade/break-phase-02.png.generation.json) |
| [田野玉砖末相原画](field-jade/break-phase-02-v2.png) | 实际生成碎石和飞屑，配准后导出 [44 × 60 收尾帧](field-jade/die-02.png)。 [提示词](field-jade/break-phase-02-v2-prompt.txt) · [实传文件路径及生成回执](field-jade/break-phase-02-v2.png.generation.json) |

图元文件头、逐帧偏移、索引顺序、占地和地图图元偏移逐一核对。原生编码后两档透明边界均在 1 像素内，可见面积偏差不超过 12%。通过隔离试装、重复安装、原包前缀核对和字节级恢复。 [水纹石夹具回执](water-seal-fixture-overlay-v1/fixture-receipt.json) · [常青树夹具回执](field-tree-fixture-overlay-v1/fixture-receipt.json) · [玉砖夹具回执](field-jade-fixture-overlay-v1/fixture-receipt.json)

从仓库根目录重放固定原包夹具，可用项目 Python/Pillow 环境运行 `python -B assets/maps/spring-native-water-field-props-v1/prepare.py water-seal --check --fixture`。将 `water-seal` 替换为 `field-tree` 或 `field-jade` 可重放另两项。三项在实际客户端中的遮挡及可破坏图元的爆毁画面待目验。
