# PVE十二张错分墙砖修复候选

18217–18228原来是12张40×40完整不透明正面错缝陶砖墙纹理，旧候选误画为同一蓝石地。新真实image_gen母图1448×1086 RGB、4列3行，每格362×362完整不透明陶砖墙；RGB PNG自身表示完全不透明，转RGBA255来自自有PNG格式，不复制原Alpha。

每格完整等比缩为160×160自有密度4帧，再整帧缩到原40×40；不蒙皮、不fit或删组件。全部12种自有原生RGBA仍独立；原DIMG全非像素字节、mode、raw offset、mapElemOffset、1×1 footprint和gridAttr3855均保留。这12项替代旧同native路径候选，不增加原地图逻辑资源分母；冻结pve-v1与families-v1均未修改。

source-contract.json保留绘图时源证据，native-source-contract.json供统一包引用。新母图prompt、真实提交/返回、四张实际附件PNG的哈希与完整递归自有画稿来源可核。773元素production-index按全文件SHA核验，不将无关其他761元素的已退役中间PNG误列为本批绘图输入；本批12源完整解码重核。旧误分及三项旧警告分别保留为被替代候选证据，不把旧source-alpha-resampled问题伪装成新自有Alpha流程。新候选继续保留分类/接缝/路径运行证据警告，视觉、接缝、挂点、原时序和运行仍未验收。

运行脚本--check只比较源、母图、完整4倍帧、native字节、PNG与清单，不写文件。本批未动统一包、实际客户端、碰撞数据、ID或Git，安装以统一包回执为准，整款仍未完成。
