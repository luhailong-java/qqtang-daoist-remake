# 道家 Q 版原生静态聊天符号（25件候选）

新增25件独立单帧候选，与上一批足球/玫瑰/信封3件互不覆盖。本目录候选已经逐字节、像素及元数据重放；实际安装以交付回执为准。用户视觉、原运行分支、时序、完整UI与整款美术均未因此通过。

选用一张内置图像工具实际生成的母图，生成次数以真实生成记录为准。25个不同完整主体按5×5行优先分格。名义等分首条横界250的邻接沟槽存在10个Alpha8–15的炸弹底缘像素（y249/x133–142），因此经授权采用明确的横界[0,253,501,752,1003,1254]，仅首条横界+3像素；纵界仍按真实宽度五等分。实际各切界通过Alpha≥8的3像素沟槽检查，y253沟槽最大Alpha2。保留每格全部附属物，不用最大连通域丢掉雨滴、筷子、引线或听筒线。等比缩放以Alpha≥8可见包络定位，完整RGBA格原样保留；整格统一仿射缩放后，超原生帧的低Alpha1–7尾像素按每件operation计数，裁掉Alpha≥8像素必须为0，否则拒绝导出。所有原生图保留原尺寸、偏移、模式和所有非像素字节，使用原创母图自己的真实Alpha。

每件原位单帧，合计25位；加上一批3件，现有28件/28位聊天表情候选，全部表情余140件/564位；第一批39符号还余11件/35位。

原生输出裁切审计：Alpha≥8裁切0像素；低Alpha1–7外围裁切60像素。完整原始母图及各RGBA切片全部保留，未删除离散附件或使用最大连通域。

[原生浅深底1倍/4倍预览](../assets/native-client-ui/emotion-static-v1/contact-native-light-dark.png) · [25槽来源结构参考](../assets/native-client-ui/emotion-static-v1/source-contact.png) · [机器清单](NATIVE_EMOTION_STATIC_20261115.json)

| 槽位 | 编号 | 保留的可见语义 |
| ---: | --- | --- |
| 1 | 084 | face bomb |
| 2 | 085 | skull |
| 3 | 098 | tilted yen-shaped glyph |
| 4 | 100 | stemmed goblet |
| 5 | 102 | lightning bolt |
| 6 | 103 | plain bomb |
| 7 | 106 | music note |
| 8 | 109 | rice and chopsticks |
| 9 | 110 | medicine capsule |
| 10 | 112 | drooping rose |
| 11 | 113 | lips |
| 12 | 116 | flexed biceps |
| 13 | 117 | ribbon gift box |
| 14 | 118 | telephone handset |
| 15 | 119 | round clock |
| 16 | 121 | television |
| 17 | 122 | smiling sun |
| 18 | 123 | crescent moon |
| 19 | 135 | slender brown drink bottle |
| 20 | 136 | drink can |
| 21 | 137 | watermelon slice |
| 22 | 138 | rain cloud |
| 23 | 139 | sun behind cloud |
| 24 | 140 | whole snowman |
| 25 | 141 | single star |

098仅确认可见倾斜¥/￥形状，精确货币或功能没有运行证据。135为细长棕色饮料瓶，137为西瓜切片，140为完整雪人，118为电话听筒。

重放：`scripts/build-native-emotion-static.py --check`；该模式不写文件。静态技术检查不能代替用户视觉或客户端运行验收。
