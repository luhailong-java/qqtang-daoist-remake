# 猪场米团砖与木箱原生动作

两个常用障碍各完成一张站立图和四张爆毁动作。米团砖保留象牙色压纹米团与朱漆底，依次表现开裂、裂口伸展、米团抬起、底座破开。木箱保留蜂蜜色木纹、金边、云纹和玉扣，四相从斜向细裂过渡到错位木板和散开碎片。 [站立与四相对照](native-contact.png)

| 图元与使用 | 站立成图 | 爆毁成图 |
| --- | --- | --- |
| 9011 米团砖，19 张地图、878 处 | [预览](9011/stand-00.png) · [站立 DIMG](9011/elem11_stand.img) | [开裂](9011/die-00.png) · [错位](9011/die-01.png) · [抬起](9011/die-02.png) · [碎裂](9011/die-03.png) · [爆毁 DIMG](9011/elem11_die.img) |
| 9012 木箱，21 张地图、872 处 | [预览](9012/stand-00.png) · [站立 DIMG](9012/elem12_stand.img) | [开裂](9012/die-00.png) · [错位](9012/die-01.png) · [抬起](9012/die-02.png) · [碎裂](9012/die-03.png) · [爆毁 DIMG](9012/elem12_die.img) |

固定 `mapElem.py` 登记各有一个图像编号。资源包有站立与爆毁两条路径，各帧维持原始画布和偏移。木箱 `canMove = 2` 的原生定义保留。最终 10 张解码画面互不相同，低、高透明阈值下的可见边界与原帧相比偏差均不超过 1 像素。 [原生占地和调用位置](source-geometry.json) · [逐帧透明边证据](manifest.json)

已通过原包隔离预检、安装、解包、重复安装和恢复，并将四个资源装入指定客户端。22 张相关地图的源字节不变，运行画面和播放节奏待实机验收。 [原始资源包隔离回执](pig-block-fixture-overlay-v1/fixture-receipt.json) · [实际安装和累计读回](installation-receipt.json)

在仓库根目录使用配有 Pillow 13.0 的 Python 执行 `python -B assets/maps/spring-native-pig-block-break-9011-9012-v1/prepare.py --check --fixture` 可复验。 [逐图实传参考和生成记录](REFERENCE_IMAGES.md)
