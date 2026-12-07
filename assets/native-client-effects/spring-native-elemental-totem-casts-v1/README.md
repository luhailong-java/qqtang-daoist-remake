# 火、冰、雷图腾

三个生效信号分别使用朱红云焰、蓝白冰莲和钴蓝电圈。固定客户端含对应的 `CMETotemFlame`、`CMETotemIce`、`CMETotemLightning` 类型和 `effect/Totem_*.eff` 直接路径。冰、雷各有一个归档配方共用同一贴图，原配方和击中逻辑从客户端读取。这次公开交付的图像与验证如下。

| 原生资源 | 画面与用途 | 逐帧回读 |
| --- | --- | --- |
| `magic0131.img` 火焰图腾 | 火星点燃、云焰推动、余烬散开 | [00](frames/131/00.png) · [01](frames/131/01.png) · [02](frames/131/02.png) · [03](frames/131/03.png) · [04](frames/131/04.png) · [05](frames/131/05.png) · [06](frames/131/06.png) · [07](frames/131/07.png) · [08](frames/131/08.png) · [09](frames/131/09.png) · [10](frames/131/10.png) · [11](frames/131/11.png) |
| `magic0132.img` 冰霜图腾 | 霜籽成形、冰莲爆发、碎晶消融 | [00](frames/132/00.png) · [01](frames/132/01.png) · [02](frames/132/02.png) · [03](frames/132/03.png) · [04](frames/132/04.png) · [05](frames/132/05.png) · [06](frames/132/06.png) · [07](frames/132/07.png) · [08](frames/132/08.png) · [09](frames/132/09.png) · [10](frames/132/10.png) · [11](frames/132/11.png) |
| `magic0133.img` 雷电图腾 | 钴蓝电圈蓄光、外扩、分岔电丝熄灭 | [00](frames/133/00.png) · [01](frames/133/01.png) · [02](frames/133/02.png) · [03](frames/133/03.png) · [04](frames/133/04.png) · [05](frames/133/05.png) · [06](frames/133/06.png) · [07](frames/133/07.png) · [08](frames/133/08.png) · [09](frames/133/09.png) · [10](frames/133/10.png) · [11](frames/133/11.png) · [12](frames/133/12.png) · [13](frames/133/13.png) · [14](frames/133/14.png) · [15](frames/133/15.png) · [16](frames/133/16.png) · [17](frames/133/17.png) · [18](frames/133/18.png) · [19](frames/133/19.png) |

单张原画包括每种图腾的点亮、扩张和消散三个阶段，逐帧使用各图腾的原生窗口和坐标。文件保留原生完整 A5 透明度直方图和 A8／A32 可见边界。火、冰配方每 100 毫秒选帧，雷每 50 毫秒选帧。五份配方的轨道、颜色、缩放和透明度关键帧均按位保留。运行时遮挡和命中反馈还需客户端目验。 [深浅背景对照](native-review.png) · [逐帧与配方证据](art-evidence.json)

生成时实际传入项目的战斗预警对照、云火爆心和飞散碎玉，分别用于元素色谱、卷云与碎晶。 [原画](totem-master.png) · [生成提示](totem-prompt.txt) · [附件路径、哈希及生成记录](totem-master.png.generation.json)

封包检查覆盖隔离预检、安装、逐帧尺寸和锚点对照、重复安装与还原。其中三个 IMG 共 44 帧。 [原版基底回执](totem-fixture-v1/fixture-receipt.json) · [客户端包副本回执](totem-live-v1/fixture-receipt.json)
