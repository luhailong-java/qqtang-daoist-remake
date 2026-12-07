# 张飞的四向脸谱、鬓发和冠巾

角色 16 的站立与走路配置独占三层各两条原生路径。站立每层四向各一帧，行走每层四向各六个位置。槽位顺序为右、背、左、正面。原配方按头底、脸谱、鬓发、冠巾绘制，三层分别绘制。共享头底 `head1` 保留原字节。

| 原生图元 | 画面用途 | 逐帧回读 |
| --- | --- | --- |
| `hair11601_stand.img` | 站立的黑发、鬓角与后发 | [00](hair/stand/00.png) · [01](hair/stand/01.png) · [02](hair/stand/02.png) · [03](hair/stand/03.png) |
| `face11601_stand.img` | 站立的肤色、眉眼、口鼻和黑须 | [00](face/stand/00.png) · [01](face/stand/01.png) · [02](face/stand/02.png) · [03](face/stand/03.png) |
| `cap11601_stand.img` | 站立的青玉金边黑绸冠巾 | [00](cap/stand/00.png) · [01](cap/stand/01.png) · [02](cap/stand/02.png) · [03](cap/stand/03.png) |
| `hair11601_walk.img` | 走路的黑发、鬓角与后发 | [00](hair/walk/00.png) · [01](hair/walk/01.png) · [02](hair/walk/02.png) · [03](hair/walk/03.png) · [04](hair/walk/04.png) · [05](hair/walk/05.png) · [06](hair/walk/06.png) · [07](hair/walk/07.png) · [08](hair/walk/08.png) · [09](hair/walk/09.png) · [10](hair/walk/10.png) · [11](hair/walk/11.png) · [12](hair/walk/12.png) · [13](hair/walk/13.png) · [14](hair/walk/14.png) · [15](hair/walk/15.png) · [16](hair/walk/16.png) · [17](hair/walk/17.png) · [18](hair/walk/18.png) · [19](hair/walk/19.png) · [20](hair/walk/20.png) · [21](hair/walk/21.png) · [22](hair/walk/22.png) · [23](hair/walk/23.png) |
| `face11601_walk.img` | 走路的肤色、眉眼、口鼻和黑须 | [00](face/walk/00.png) · [01](face/walk/01.png) · [02](face/walk/02.png) · [03](face/walk/03.png) · [04](face/walk/04.png) · [05](face/walk/05.png) · [06](face/walk/06.png) · [07](face/walk/07.png) · [08](face/walk/08.png) · [09](face/walk/09.png) · [10](face/walk/10.png) · [11](face/walk/11.png) · [12](face/walk/12.png) · [13](face/walk/13.png) · [14](face/walk/14.png) · [15](face/walk/15.png) · [16](face/walk/16.png) · [17](face/walk/17.png) · [18](face/walk/18.png) · [19](face/walk/19.png) · [20](face/walk/20.png) · [21](face/walk/21.png) · [22](face/walk/22.png) · [23](face/walk/23.png) |
| `cap11601_walk.img` | 走路的青玉金边黑绸冠巾 | [00](cap/walk/00.png) · [01](cap/walk/01.png) · [02](cap/walk/02.png) · [03](cap/walk/03.png) · [04](cap/walk/04.png) · [05](cap/walk/05.png) · [06](cap/walk/06.png) · [07](cap/walk/07.png) · [08](cap/walk/08.png) · [09](cap/walk/09.png) · [10](cap/walk/10.png) · [11](cap/walk/11.png) · [12](cap/walk/12.png) · [13](cap/walk/13.png) · [14](cap/walk/14.png) · [15](cap/walk/15.png) · [16](cap/walk/16.png) · [17](cap/walk/17.png) · [18](cap/walk/18.png) · [19](cap/walk/19.png) · [20](cap/walk/20.png) · [21](cap/walk/21.png) · [22](cap/walk/22.png) · [23](cap/walk/23.png) |

内置图像工具实际附入项目张飞原画、已接入待机序列和触发序列，生成十二个独立头部元件。背向脸谱槽使用新绘正脸作为独立底片，供检验背向的遮挡。鬓发和冠巾分别完整遮住底片。侧面的颈领交界由专属鬓发遮住共享头底露出的窄缝。行走只在原挂点内微调发梢、巾尾和胡须。 [独立部件母图](zhang-head-layers-master.png) · [实际附件和生成回执](zhang-head-layers-master.png.generation.json) · [站立分层对照](stand-composition.png) · [行走对照](walk-composition.png)

84 个槽位的尺寸、挂点、重复关系、A5 全直方图和 A8／A32 可见窗逐帧对照。原版基底和当前客户端包副本均通过安装、读回、重复安装与还原。新衣甲与腿的完整对局组合仍待客户端目验。 [逐帧遮挡及路径证据](art-evidence.json) · [原版基底回执](zhang-head-fixture-v1/fixture-receipt.json) · [客户端包副本回执](zhang-head-live-v1/fixture-receipt.json)
