# 第一种翅膀锻造光效

注册形态 `wing1` 对应六种颜色以及无后缀、左、右三条配方路径。无后缀使用双翼，左右共用单翼图元，左轨按原 X 轴负缩放镜像，右轨用同一画稿。四个图元各 12 帧，按原配方每 100 毫秒播放，保留原生挂点和绘制层。

| 原生图元 | 实际路径 | 画面用途 | 帧序号与原生读回 |
| --- | --- | --- | --- |
| `magic0158.img` | 无后缀配方 | 红、绿两色走暖羽片绘制，绿色配方的该层保留原蓝色乘色 | [00](frames/158/00.png) · [01](frames/158/01.png) · [02](frames/158/02.png) · [03](frames/158/03.png) · [04](frames/158/04.png) · [05](frames/158/05.png) · [06](frames/158/06.png) · [07](frames/158/07.png) · [08](frames/158/08.png) · [09](frames/158/09.png) · [10](frames/158/10.png) · [11](frames/158/11.png) |
| `magic0159.img` | 无后缀配方 | 白、黑、蓝、紫四种薄羽光 | [00](frames/159/00.png) · [01](frames/159/01.png) · [02](frames/159/02.png) · [03](frames/159/03.png) · [04](frames/159/04.png) · [05](frames/159/05.png) · [06](frames/159/06.png) · [07](frames/159/07.png) · [08](frames/159/08.png) · [09](frames/159/09.png) · [10](frames/159/10.png) · [11](frames/159/11.png) |
| `magic0168.img` | 左、右配方共用 | 红、绿两色的单翼暖羽片 | [00](frames/168/00.png) · [01](frames/168/01.png) · [02](frames/168/02.png) · [03](frames/168/03.png) · [04](frames/168/04.png) · [05](frames/168/05.png) · [06](frames/168/06.png) · [07](frames/168/07.png) · [08](frames/168/08.png) · [09](frames/168/09.png) · [10](frames/168/10.png) · [11](frames/168/11.png) |
| `magic0169.img` | 左、右配方共用 | 白、黑、蓝、紫四种单翼薄羽光 | [00](frames/169/00.png) · [01](frames/169/01.png) · [02](frames/169/02.png) · [03](frames/169/03.png) · [04](frames/169/04.png) · [05](frames/169/05.png) · [06](frames/169/06.png) · [07](frames/169/07.png) · [08](frames/169/08.png) · [09](frames/169/09.png) · [10](frames/169/10.png) · [11](frames/169/11.png) |

原始画面来自项目已安装的素翎鹤翼，用原有双翼和单翼的展翅、半合、收翅画稿转换色调并制作光迹。逐帧保留原生 A5 透明度分布、A8／A32 可见窗、尺寸和有符号偏移。 [双翼展](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-04.png) · [双翼半合](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-05.png) · [双翼收](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-06.png) · [单翼展](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-10.png) · [单翼半合](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-09.png) · [单翼收](../../native-client-world/spring-native-crane-orchid-wings-v1/crane/frame-08.png)

五种翅膀形态的 90 条原生配方均已核对。此批完成第一种形态的 18 条实际配方，第二至第五种继续使用既有显示资源。当前客户端中的实际角色遮挡与播放速度待目验。 [六色与左、右叠放对照](native-review.png) · [时间轴](timeline-preview.png) · [逐帧画稿和原生登记](art-evidence.json) · [原版包回执](forge-wing1-fixture-v1/fixture-receipt.json) · [客户端包副本回执](forge-wing1-live-v1/fixture-receipt.json)
