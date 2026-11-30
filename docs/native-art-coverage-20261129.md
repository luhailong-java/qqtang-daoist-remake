# 整款原生美术覆盖账

按固定源归档路径、当前候选字节和所给静态安装回执核对。此脚本未读取实际客户端目录、未运行原程序，报告不是运行时或用户视觉验收。

清单：`assets/native-client-bundle/review-v1/manifest.json`，SHA `d6eed479a0d6b5b6fe856e07784182fc81e228e07d41883394346ac1c83925b6`。

回执：`docs/native-client-installation-20261130-spring-room-shop.json`，SHA `e7f7df0d6ecdf4dde79d0f89471d05bc9d62962bbef56582fafb823c539b206e`，捕获日期2026-11-30。

当前清单的完整路径／源SHA／安装SHA及可用帧计数与所给回执绑定。下列已装数仅证明该回执捕获时的快照。

11972仅为固定归档已确认独立图片路径，另有89音频、5个SWF/WMV/QBV呈现媒体、1个不透明profile文件和单列40个PE文件。源backup／备用路径、未证加载分支及PE依赖库均不能组成“整款完成百分比”。当前不提供该百分比。

| 类别 | 归档路径 | 当前清单选中 | 回执绑定已装 | 有合格原生候选 | 尚无原生候选 |
| --- | ---: | ---: | ---: | ---: | ---: |
| audio | 89 | 0 | 0 | 0 | 89 |
| font-atlas | 1 | 0 | 0 | 0 | 1 |
| inventory-icons | 3205 | 3205 | 3205 | 3205 | 0 |
| launcher-standalone-images | 1 | 1 | 1 | 1 | 0 |
| maps-and-map-previews | 1760 | 320 | 320 | 320 | 980 |
| opaque-nonmedia | 1 | 0 | 0 | 0 | 1 |
| startup-and-presentation-media | 5 | 0 | 0 | 0 | 5 |
| ui | 1005 | 1005 | 1005 | 1005 | 0 |
| world-characters-costumes-effects | 6000 | 73 | 73 | 73 | 5927 |

已选`res/uiRes/icon/cladorn/cladorn568.img`按精确路径、源SHA、原头和原尾检查，仅解释已知声明像素；516字节未知尾完整保留。该项strictDeclaredStructureAccepted=false，完整容器语义与运行仍未知。此精确例外不推广到其他文件。

资源path与帧位分开统计：JSON逐路径保留原归档declared/nonempty、候选实际编码declared/nonempty、清单列出的frame记录数和回执的三类计数。nonempty指原生结构非空记录，不证明Alpha可见、实际加载或姿态验收。未知元数据不填0；音频／呈现媒体不假设图像帧数。旧login缺省结构空位与新增火焰真实空位不会被nonempty覆盖。

“有合格原生候选”指至少一个清单的技术默认子集，不等于用户视觉／原Alpha独立轮廓／原时序／挂点或运行已通过。已生成但尚未形成完整原生manifest的画稿不算已完成原生资源；97实体的101份未证动作绑定母稿单列。

逐路径JSON还保留未进默认子集的候选、待补原因、源packed/loose冲突和潜在备用标记。两个pet100源路径存在packed/loose不同SHA，实际加载优先级没有用静态归档猜测。

字体`res/GBK12.bmp`、启动媒体、独立图标、PE内嵌图标／对话框／标题、PYC商品名说明和运行动态品牌均单列；本图像安装回执不能替它们证明完成。所有UI、世界、地图、整款及手游完成标记保持false。

本次有0份非当前清单的候选manifest错误，未按错误项增加覆盖；详见JSON。

重放示例：`python -B scripts/audit-native-art-coverage.py --manifest assets/native-client-bundle/review-v1/manifest.json --installation <所用回执.json> --output-json <本JSON路径> --check`。该模式只比较输出，不写文件。
