# 六项原生地砖

复用已有的自有沙地、城镇铺石、矿洞石地与草地画稿。六条独立资源路径出现在 97 张源地图的地面层，合计 17,985 处正值放置。沙地 1001 和 1012 各自保留原生资源路径，两条路径在源包中共享图像。

| 图元 | 源地图数 | 放置数 |
| --- | ---: | ---: |
| 1001 沙地 | 26 | 3,906 |
| 1012 沙地 | 19 | 2,642 |
| 3002 浅色铺石 | 21 | 2,394 |
| 3003 深色铺石 | 19 | 1,973 |
| 4003 矿洞石地 | 26 | 5,010 |
| 12001 草地 | 15 | 2,060 |

从各自的自有画稿取不透明方形，等比缩到 40×40。沿用 1142 的接缝处理，只调整原生帧外沿两像素。解码后逐像素核对两轴接缝与 1,600 个不透明像素，保留各条路径的一帧、一方向及偏移。已检查无缝重复预览，实机画面验收待记录。 [重复铺贴预览](repeat-preview.png) · [安装输入](manifest.json) · [固定源几何](source-geometry.json)

```powershell
python -B assets/maps/spring-native-shared-floor-completion-v1/prepare.py --check
python -B assets/maps/spring-native-shared-floor-completion-v1/prepare.py --check --verify-source
```

第二条命令同时读取本机固定参考包和地图索引，重查源资源帧窗口及放置数。

六条地砖资源已装入指定原生客户端，并通过逐帧读回、重复安装和隔离回滚。 [实际安装回执](installation-receipt.json)
