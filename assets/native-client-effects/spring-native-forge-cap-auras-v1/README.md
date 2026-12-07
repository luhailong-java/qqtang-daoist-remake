# 锻造帽饰动态光效

五种帽饰和六种染色按锻造配置与客户端服务模块的选择路径绑定到 30 份原生配方。每张原生资源保留 12 个位置，按每帧 100 毫秒的原有配方运行。帽饰 3 叠加两条独立光迹，帽饰 5 根据颜色使用单层、重复层或附加染色层。

| 原生资源 | 实际消费者 | 画面用途 | 逐帧回读 |
| --- | --- | --- | --- |
| `magic0151.img` | 帽饰 5 | 沿帽饰外缘轮转的浅金光粒 | [00](frames/151/00.png) · [01](frames/151/01.png) · [02](frames/151/02.png) · [03](frames/151/03.png) · [04](frames/151/04.png) · [05](frames/151/05.png) · [06](frames/151/06.png) · [07](frames/151/07.png) · [08](frames/151/08.png) · [09](frames/151/09.png) · [10](frames/151/10.png) · [11](frames/151/11.png) |
| `magic0152.img` | 帽饰 5 的蓝、红、绿、紫配方 | 与光粒同相位的额外染色风晕 | [00](frames/152/00.png) · [01](frames/152/01.png) · [02](frames/152/02.png) · [03](frames/152/03.png) · [04](frames/152/04.png) · [05](frames/152/05.png) · [06](frames/152/06.png) · [07](frames/152/07.png) · [08](frames/152/08.png) · [09](frames/152/09.png) · [10](frames/152/10.png) · [11](frames/152/11.png) |
| `magic0153.img` | 帽饰 4 | 大范围但低透明度的双段云弧和微芒 | [00](frames/153/00.png) · [01](frames/153/01.png) · [02](frames/153/02.png) · [03](frames/153/03.png) · [04](frames/153/04.png) · [05](frames/153/05.png) · [06](frames/153/06.png) · [07](frames/153/07.png) · [08](frames/153/08.png) · [09](frames/153/09.png) · [10](frames/153/10.png) · [11](frames/153/11.png) |
| `magic0154.img` | 帽饰 1 和 3 | 在帽尖附近短距摆动的小星光 | [00](frames/154/00.png) · [01](frames/154/01.png) · [02](frames/154/02.png) · [03](frames/154/03.png) · [04](frames/154/04.png) · [05](frames/154/05.png) · [06](frames/154/06.png) · [07](frames/154/07.png) · [08](frames/154/08.png) · [09](frames/154/09.png) · [10](frames/154/10.png) · [11](frames/154/11.png) |
| `magic0155.img` | 帽饰 2 和 3 | 向外展开再淡去的细长风迹，帽饰 3 另叠小星光 | [00](frames/155/00.png) · [01](frames/155/01.png) · [02](frames/155/02.png) · [03](frames/155/03.png) · [04](frames/155/04.png) · [05](frames/155/05.png) · [06](frames/155/06.png) · [07](frames/155/07.png) · [08](frames/155/08.png) · [09](frames/155/09.png) · [10](frames/155/10.png) · [11](frames/155/11.png) |

选用项目已有天降提示中的星光、珍珠和风丝，以及救援画稿的云弧，按各帽饰光效的挂点、层数和原生透明度重新编排。逐帧出处、取样窗、位置、缩放和旋转可核。 [星光与珍珠](../../effects/spring-sky-bubble-landing-v1/01-cue.png) · [轻风线](../../effects/spring-sky-bubble-landing-v1/02-descend.png) · [云弧](../../effects/states/rescue-upper-cloud-arc/00.png) · [月牙](../../effects/spring-player-event-motion-v1/rescued-02-peak.png) · [逐帧出处](art-evidence.json)

60 帧的原生坐标、完整 A5 透明度分布和 A8／A32 可见窗逐一对照。细风迹末帧沿用原生仅低透明可见的状态。两套隔离包通过安装、读回、重复安装和还原。实际客户端中帽饰与人物的前后叠放待目验。 [六色组合](native-review.png) · [原生帧时间对照](timeline-preview.png) · [原版基底回执](forge-cap-fixture-v1/fixture-receipt.json) · [客户端包副本回执](forge-cap-live-v1/fixture-receipt.json)
