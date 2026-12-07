# 墨角灵狸、如意芝灵、玉掌竹熊原生站姿

三种临时变身各补齐四向站姿，共 12 帧。固定源容器逐帧解码后，三者的原生次序均为向右、背面、向左、正面。每个槽用对应朝向的原创画稿。行走序列仍待完成。

| 角色 | 原生读回帧 | 画面用途 |
| --- | --- | --- |
| 42 墨角灵狸 | [向右](42/stand-00.png) · [背面](42/stand-01.png) · [向左](42/stand-02.png) · [正面](42/stand-03.png) | 墨色狐毛、玉角、绿衣和云纹尾巴随方向换视图。背面保留后襟纹样，尾根处保持连接。 |
| 43 如意芝灵 | [向右](43/stand-00.png) · [背面](43/stand-01.png) · [向左](43/stand-02.png) · [正面](43/stand-03.png) | 新绘高一点的如意伞盖，为 36×61 的帧窗保留玉云纹、红穗、可辨的左右侧脸和站姿鞋底。 |
| 44 玉掌竹熊 | [向右](44/stand-00.png) · [背面](44/stand-01.png) · [向左](44/stand-02.png) · [正面](44/stand-03.png) | 使用原有画稿中四个实际独立的透明轮廓，耳叶方向、背襟与两侧头部体积保持清楚。 |

| 本次使用的母稿 | 参考与逐图记录 |
| --- | --- |
| [墨角灵狸新母稿](ink-fox-compact-master.png) | 实传[角色身份画](../../../characters/motion-generated/transformations/avatar-42-ink-horn-fox/master.png)和[已有四向稿](../../../characters/motion-generated/transformations/avatar-42-ink-horn-fox/idle-four-directions-v1.png)，一并登记在[生成记录](ink-fox-compact-master.png.generation.json)。 |
| [如意芝灵新母稿](lingzhi-compact-master.png) | 实传[角色身份画](../../../characters/motion-generated/transformations/avatar-43-ruyi-lingzhi-spirit/master.png)和[已有四向稿](../../../characters/motion-generated/transformations/avatar-43-ruyi-lingzhi-spirit/idle-four-directions-v1.png)，一并登记在[生成记录](lingzhi-compact-master.png.generation.json)。 |
| [玉掌竹熊现有四向稿](../../../characters/motion-generated/transformations/avatar-44-jade-palm-bamboo-bear/idle-four-directions-v1.png) | 已有母稿相邻轮廓跨越等分中线，按各自 alpha 连通包络重新划定裁取区。 [母稿生成记录](../../../characters/motion-generated/transformations/avatar-44-jade-palm-bamboo-bear/idle-four-directions-v1.png.generation.json) |

新画稿由宿主内置工具生成，工具未披露实际型号和画质。固定 Player INI 分别绑定 Body14201、Body14301、Body14401。灵狸两侧原槽的实际窗宽高均为 71×73，原非透明主体为各自 48×59 的区域，每个槽另有一个远离主体的孤点。新画稿按原主体区域和脚底配准，完整容器窗和挂点保留。 [历史源索引与 Player INI](../../../characters/motion-generated/transformations/native-body-direction-evidence.json)

[原生挂点预览](native-contact.png) · [逐帧与透明组件证据](art-evidence.json) · [安装夹具回执](temporary-standing-second-fixture-v1/fixture-receipt.json)

读回保持原生容器的非像素字节与脚底位置。对照各原主体，透明边界最大差 1 像素，覆盖像素量最大差 11.79%。隔离夹具通过预检、安装、读回、重复安装和还原。实际变身触发和角色叠层仍待原生实机验收。
