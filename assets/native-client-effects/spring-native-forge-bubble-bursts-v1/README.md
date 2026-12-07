# 泡泡装扮爆发

锻造配置登记五种泡泡外观和白、黑、蓝、红、绿、紫六色。30 份对局配方沿用对应资源的 RGB 染色。暖白云气和珍珠光点作为贴图亮部，染色后仍能分辨振幅和消散阶段。

| 资源 | 对局入口 | 画面用途 | 原生位置回读 |
| --- | --- | --- | --- |
| `magic0167.img` | 泡泡装扮 2 至 5 | 暖白如意云纹撑开后散去，八相位按原样连播两次 | [00](frames/167/00.png) · [01](frames/167/01.png) · [02](frames/167/02.png) · [03](frames/167/03.png) · [04](frames/167/04.png) · [05](frames/167/05.png) · [06](frames/167/06.png) · [07](frames/167/07.png) · [08](frames/167/08.png) · [09](frames/167/09.png) · [10](frames/167/10.png) · [11](frames/167/11.png) · [12](frames/167/12.png) · [13](frames/167/13.png) · [14](frames/167/14.png) · [15](frames/167/15.png) |
| `magic0180.img` | 泡泡装扮 1 | 玉白珍珠烟花从蓄亮到飞散，18 张独立相位 | [00](frames/180/00.png) · [01](frames/180/01.png) · [02](frames/180/02.png) · [03](frames/180/03.png) · [04](frames/180/04.png) · [05](frames/180/05.png) · [06](frames/180/06.png) · [07](frames/180/07.png) · [08](frames/180/08.png) · [09](frames/180/09.png) · [10](frames/180/10.png) · [11](frames/180/11.png) · [12](frames/180/12.png) · [13](frames/180/13.png) · [14](frames/180/14.png) · [15](frames/180/15.png) · [16](frames/180/16.png) · [17](frames/180/17.png) |

内置图像入口本批达到使用上限。火云来自项目原有的春节云火四相位，珍珠闪光来自原有复生动画的弧光与月屑。本批以原画裁片重新排了动画关键相位，并按原配方的运行时染色调整每帧明度。 [聚光](../../effects/spring-cloudfire-burst-v1/01-ignite.png) · [爆心](../../effects/spring-cloudfire-burst-v1/02-peak.png) · [散开](../../effects/spring-cloudfire-burst-v1/03-disperse.png) · [余烬](../../effects/spring-cloudfire-burst-v1/04-embers.png) · [复生弧光](../../effects/spring-player-event-motion-v1/respawn-01-enter.png) · [复生月火](../../effects/spring-player-event-motion-v1/respawn-02-peak.png) · [复生月屑](../../effects/spring-player-event-motion-v1/respawn-03-release.png)

精确回读 34 个槽位，其中 26 张不同图。保留每个锚点、A8／A32 可见窗和原版 A5 透明度直方图。装扮 2 至 5 的主体间隔为 50 毫秒，装扮 1 为 45 毫秒。配方 4 和 5 的附带层仍随原配方读取。改动在隔离副本通过装包、读回、重复安装和还原。实际对局混色、叠层和触发目验待做。 [六色对照](native-review.png) · [实际原画与消费者证据](art-evidence.json) · [原版隔离回执](forge-bubble-fixture-v1/fixture-receipt.json) · [现有客户端包副本回执](forge-bubble-live-v1/fixture-receipt.json)
