# 地图遮蔽物触发

八件场景道具补齐 33 帧触发反馈，覆盖 66 张地图、251 个放置点。固定源注册的八项均为 `canHide=1`，图号对应各自同名的原生触发资源。

| 道具 | 原生读回帧 | 画面用途 |
| --- | --- | --- |
| 1008 红花亭 | [左倾](1008/trigger-00.png) · [回正](1008/trigger-01.png) · [右倾](1008/trigger-02.png) | 红花随亭身短摇，花瓣在花槽两侧切换。 |
| 1010 金花亭 | [左倾](1010/trigger-00.png) · [回正](1010/trigger-01.png) · [右倾](1010/trigger-02.png) | 金花随暖金檐口短摇，保持本组花色和花槽。 |
| 3005 朱红神龛 | [静止](3005/trigger-00.png) · [出云](3005/trigger-01.png) · [云团展开](3005/trigger-02.png) · [余云](3005/trigger-03.png) | 灯笼和龛门留在原位，沿屋檐和两侧散开浅玉云。 |
| 9013 窄木亭 | [原站姿](9013/trigger-00.png) · [顶板松动](9013/trigger-01.png) · [顶板抬起](9013/trigger-02.png) | 屋顶抬起时冒出贴边的木屑与小云。 |
| 12011 金顶亭 | [左移](12011/trigger-00.png) · [右移](12011/trigger-01.png) · [再左移](12011/trigger-02.png) · [再右移](12011/trigger-03.png) · [云团出现](12011/trigger-04.png) · [云团展开](12011/trigger-05.png) | 金顶沿槽位短摇，云团绕过亭檐。 |
| 12012 象牙顶亭 | [左移](12012/trigger-00.png) · [右移](12012/trigger-01.png) · [再左移](12012/trigger-02.png) · [再右移](12012/trigger-03.png) · [云团出现](12012/trigger-04.png) · [云团展开](12012/trigger-05.png) | 象牙顶在云团经过时仍保留暖金柱、门洞和草边。 |
| 10014 玉嵌守门雕像 | [微亮](10014/trigger-00.png) · [亮起](10014/trigger-01.png) · [褪光](10014/trigger-02.png) · [余光](10014/trigger-03.png) | 暖光掠过眼窝与门洞。 |
| 14106 红顶屋 | [原站姿](14106/trigger-00.png) · [屋顶左摇](14106/trigger-01.png) · [回位](14106/trigger-02.png) · [屋顶右摇](14106/trigger-03.png) | 红檐短促摆动，石基与蓝窗保持同一视觉接地点。 |

| 透明母稿 | 实际传入的项目原图 | 生成记录 |
| --- | --- | --- |
| [两种花亭](desert-flowers-master.png) | [红花亭](../desert/pieces/1008-desert-v1.png) · [金花亭](../desert/pieces/1010-desert-v1.png) | [花亭记录](desert-flowers-master.png.generation.json) |
| [神龛与木亭](shrine-kiosk-master.png) | [红神龛](../town/pieces/3005-red-shrine.png) · [窄木亭](../pig/pieces/9013-narrow-kiosk-v2.png) | [神龛和木亭记录](shrine-kiosk-master.png.generation.json) |
| [金顶与象牙顶](dome-kiosks-master.png) | [金顶亭](../sculpture/pieces/12011-gold-kiosk.png) · [象牙顶亭](../sculpture/pieces/12012-ivory-kiosk.png) | [圆顶亭记录](dome-kiosks-master.png.generation.json) |
| [守门雕像与红顶屋](roof-guardian-master.png) | [守门雕像](../treasure/pieces/10014-treasure-v1.png) · [红顶屋](../box/pieces/14106-red-roof-house-block-v2.png) | [守门雕像与红顶屋记录](roof-guardian-master.png.generation.json) |

逐图记录保存实传提示词、参考图用途、原图哈希和宿主目标配置。实际模型与画质档位由宿主管理，工具未披露。窄木亭开头、红顶屋开头和回位沿用已接入原创站姿，并按原生透明边缘阈值校正。双圆顶亭的外侧云团按原生帧窗收紧，中央造型及金、象牙色区分保留。

[原生读回总览](native-contact.png) · [逐帧与地图绑定证据](art-evidence.json) · [安装夹具回执](hide-props-fixture-v1/fixture-receipt.json)

八条资源通过源注册、地图放置与应用读回校验。进包前后尺寸、位移和容器非像素字节一致。读回的透明边界最大差 1 像素，覆盖像素量最大差 11.40%。夹具的预检、重复安装和恢复通过，动画触发时机待实机验证。
