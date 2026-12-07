# 张飞的四向站走灰阶部件

原生文件名解析器在显示标志 `0x80` 置位时使用同编号的 `_m.img`。鬓发、冠巾和衣甲在固定客户端包中各有站立、行走两份伴随资源。脸谱和腿的类别也经过通用命名分支，固定包中没有这四个灰阶实体。六种全身动作的灰阶已经单独交付。

| 原生路径 | 画面用途 | 帧位和灰阶读回 |
| --- | --- | --- |
| `hair11601_stand_m.img` | 站立鬓发 | [00](hair/stand/00.png) · [01](hair/stand/01.png) · [02](hair/stand/02.png) · [03](hair/stand/03.png) |
| `cap11601_stand_m.img` | 站立冠巾 | [00](cap/stand/00.png) · [01](cap/stand/01.png) · [02](cap/stand/02.png) · [03](cap/stand/03.png) |
| `cloth11601_stand_m.img` | 站立衣甲 | [00](cloth/stand/00.png) · [01](cloth/stand/01.png) · [02](cloth/stand/02.png) · [03](cloth/stand/03.png) |
| `hair11601_walk_m.img` | 走路鬓发 | [00](hair/walk/00.png) · [01](hair/walk/01.png) · [02](hair/walk/02.png) · [03](hair/walk/03.png) · [04](hair/walk/04.png) · [05](hair/walk/05.png) · [06](hair/walk/06.png) · [07](hair/walk/07.png) · [08](hair/walk/08.png) · [09](hair/walk/09.png) · [10](hair/walk/10.png) · [11](hair/walk/11.png) · [12](hair/walk/12.png) · [13](hair/walk/13.png) · [14](hair/walk/14.png) · [15](hair/walk/15.png) · [16](hair/walk/16.png) · [17](hair/walk/17.png) · [18](hair/walk/18.png) · [19](hair/walk/19.png) · [20](hair/walk/20.png) · [21](hair/walk/21.png) · [22](hair/walk/22.png) · [23](hair/walk/23.png) |
| `cap11601_walk_m.img` | 走路冠巾 | [00](cap/walk/00.png) · [01](cap/walk/01.png) · [02](cap/walk/02.png) · [03](cap/walk/03.png) · [04](cap/walk/04.png) · [05](cap/walk/05.png) · [06](cap/walk/06.png) · [07](cap/walk/07.png) · [08](cap/walk/08.png) · [09](cap/walk/09.png) · [10](cap/walk/10.png) · [11](cap/walk/11.png) · [12](cap/walk/12.png) · [13](cap/walk/13.png) · [14](cap/walk/14.png) · [15](cap/walk/15.png) · [16](cap/walk/16.png) · [17](cap/walk/17.png) · [18](cap/walk/18.png) · [19](cap/walk/19.png) · [20](cap/walk/20.png) · [21](cap/walk/21.png) · [22](cap/walk/22.png) · [23](cap/walk/23.png) |
| `cloth11601_walk_m.img` | 走路衣甲 | [00](cloth/walk/00.png) · [01](cloth/walk/01.png) · [02](cloth/walk/02.png) · [03](cloth/walk/03.png) · [04](cloth/walk/04.png) · [05](cloth/walk/05.png) · [06](cloth/walk/06.png) · [07](cloth/walk/07.png) · [08](cloth/walk/08.png) · [09](cloth/walk/09.png) · [10](cloth/walk/10.png) · [11](cloth/walk/11.png) · [12](cloth/walk/12.png) · [13](cloth/walk/13.png) · [14](cloth/walk/14.png) · [15](cloth/walk/15.png) · [16](cloth/walk/16.png) · [17](cloth/walk/17.png) · [18](cloth/walk/18.png) · [19](cloth/walk/19.png) · [20](cloth/walk/20.png) · [21](cloth/walk/21.png) · [22](cloth/walk/22.png) · [23](cloth/walk/23.png) |

84 个原生位置由对应原创彩色动作降为灰阶，其中 78 张不同。衣甲走路有六个彩色与灰阶窗口不同的原生位置，先按绝对挂点对齐再落入灰阶窗口。全部文件保留原生尺寸、挂点、透明度编码及重复关系。去除每帧边缘孤点后的 A8／A32 最大面积差为 1.36%。衣甲最外可见像素允许随孤点收缩最多 3 像素，头发与冠巾的可见框不变。七个背面站走画面分别校验灰阶鬓发和冠巾对彩色脸谱底片的覆盖。 [原生灰阶帧对照](native-contact.png) · [逐帧覆盖及路由证据](art-evidence.json)

以固定原包和已经包含彩色配对的客户端包副本验证安装、读回、重复安装和还原。实际对局触发灰阶及缺少伴随实体时的临场表现待目验。 [原版基底回执](zhang-basic-gray-fixture-v1/fixture-receipt.json) · [客户端包副本回执](zhang-basic-gray-live-v1/fixture-receipt.json)
