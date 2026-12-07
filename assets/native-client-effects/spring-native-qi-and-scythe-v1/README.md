# 气拳与死镰

气拳的玉色轮廓用拳尖、风头区分对应方向。死镰用紫银月缘和短云纹识别，风带由玉绿和米金交织。八份方向效果配方读取六个原生贴图，共回读 88 帧。

| 实际资源 | 用途 | 原生帧 |
| --- | --- | --- |
| `magic0084.img` 横向气拳 | 左右共用拳形，淡玉色从凝聚到松散 | [01](frames/0084/00.png) · [02](frames/0084/01.png) · [03](frames/0084/02.png) · [04](frames/0084/03.png) · [05](frames/0084/04.png) · [06](frames/0084/05.png) · [07](frames/0084/06.png) · [08](frames/0084/07.png) · [09](frames/0084/08.png) · [10](frames/0084/09.png) · [11](frames/0084/10.png) · [12](frames/0084/11.png) · [13](frames/0084/12.png) · [14](frames/0084/13.png) · [15](frames/0084/14.png) · [16](frames/0084/15.png) · [17](frames/0084/16.png) · [18](frames/0084/17.png) |
| `magic0085.img` 向下气拳 | 四指向下的起手、压势和散开 | [01](frames/0085/00.png) · [02](frames/0085/01.png) · [03](frames/0085/02.png) · [04](frames/0085/03.png) · [05](frames/0085/04.png) · [06](frames/0085/05.png) · [07](frames/0085/06.png) · [08](frames/0085/07.png) · [09](frames/0085/08.png) · [10](frames/0085/09.png) · [11](frames/0085/10.png) · [12](frames/0085/11.png) · [13](frames/0085/12.png) · [14](frames/0085/13.png) · [15](frames/0085/14.png) · [16](frames/0085/15.png) · [17](frames/0085/16.png) · [18](frames/0085/17.png) · [19](frames/0085/18.png) |
| `magic0086.img` 向上气拳 | 四指向上的抬升、亮峰和回落 | [01](frames/0086/00.png) · [02](frames/0086/01.png) · [03](frames/0086/02.png) · [04](frames/0086/03.png) · [05](frames/0086/04.png) · [06](frames/0086/05.png) · [07](frames/0086/06.png) · [08](frames/0086/07.png) · [09](frames/0086/08.png) · [10](frames/0086/09.png) · [11](frames/0086/10.png) · [12](frames/0086/11.png) · [13](frames/0086/12.png) · [14](frames/0086/13.png) · [15](frames/0086/14.png) · [16](frames/0086/15.png) · [17](frames/0086/16.png) · [18](frames/0086/17.png) · [19](frames/0086/18.png) |
| `magic0093.img` 死镰主体 | 四方向共用的弯月锐缘，随攻击连贯展开和收束 | [01](frames/0093/00.png) · [02](frames/0093/01.png) · [03](frames/0093/02.png) · [04](frames/0093/03.png) · [05](frames/0093/04.png) · [06](frames/0093/05.png) · [07](frames/0093/06.png) |
| `magic0096.img` 共用横向尾迹 | 左右气拳和死镰共用的横向风带 | [01](frames/0096/00.png) · [02](frames/0096/01.png) · [03](frames/0096/02.png) · [04](frames/0096/03.png) · [05](frames/0096/04.png) · [06](frames/0096/05.png) · [07](frames/0096/06.png) · [08](frames/0096/07.png) · [09](frames/0096/08.png) · [10](frames/0096/09.png) · [11](frames/0096/10.png) · [12](frames/0096/11.png) · [13](frames/0096/12.png) · [14](frames/0096/13.png) · [15](frames/0096/14.png) |
| `magic0097.img` 共用竖向尾迹 | 上下气拳和死镰共用的纵向旋风 | [01](frames/0097/00.png) · [02](frames/0097/01.png) · [03](frames/0097/02.png) · [04](frames/0097/03.png) · [05](frames/0097/04.png) · [06](frames/0097/05.png) · [07](frames/0097/06.png) · [08](frames/0097/07.png) · [09](frames/0097/08.png) · [10](frames/0097/09.png) |

气拳与死镰各用一张内置图像工具母版。生成时实际传入的自有参考图、用途和文件哈希可查。 [气拳画稿](fist-master.png) · [气拳生成记录](fist-master.png.generation.json) · [死镰画稿](scythe-master.png) · [死镰生成记录](scythe-master.png.generation.json)

原生帧位由画稿关键相位和过渡导出，保留可见窗、透明度分布、偏移和原配方。安装前通过隔离装包、解码、重复安装和还原。深浅背景对比图显示，气拳主体的柔光、死镰月缘和共有风带分三个亮度层级。正式客户端里的遮挡、命中叠层和节奏待验收。 [原生对照](native-review.png) · [逐帧配方证据](art-evidence.json) · [安装读回](installation-receipt.json)
