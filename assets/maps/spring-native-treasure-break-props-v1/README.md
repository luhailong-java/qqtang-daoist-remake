# 夺宝地图金木宝箱与云水玉砖

两件一格物件均包含站姿和四相破坏。原生配置使用图元 10005 和 10008，分别在 25 张地图的 1,257 处和 23 张地图的 770 处使用。每相沿用原帧窗口、图像偏移和全部非像素字节。透明包围框与原帧相差最多 1 像素，两个 Alpha 阈值的覆盖面积误差逐相低于 12%。原生末相保留零散碎屑。 [原生解码预览](native-contact.png) · [逐图定位、放置与透明度](render-evidence.json)

| 实际交付路径 | 用途 |
| --- | --- |
| [10005/stand-00.png](10005/stand-00.png) | 金木宝箱站立 |
| [10005/die-00.png](10005/die-00.png) | 锁及木面露出细裂纹 |
| [10005/die-01.png](10005/die-01.png) | 锁盖抬起及木框断开 |
| [10005/die-02.png](10005/die-02.png) | 铜金装饰与箱体裂成独立大块 |
| [10005/die-03.png](10005/die-03.png) | 红漆与暖金末相碎屑 |
| [10008/stand-00.png](10008/stand-00.png) | 沿用现有原创云水玉砖作站立图 |
| [10008/die-00.png](10008/die-00.png) | 玉砖云水纹破出第一道裂纹 |
| [10008/die-01.png](10008/die-01.png) | 青玉倒角脱离与裂口增加 |
| [10008/die-02.png](10008/die-02.png) | 青玉四个大块完全分离 |
| [10008/die-03.png](10008/die-03.png) | 玉、铜金末相碎屑 |

第一张透明母图提供两组初期裂纹及抬起相。实传本项目原有宝箱、云水玉砖、抢包山玉砖爆毁预览及宝藏火盆画风。第二张母图修正宝箱站姿与分裂轮廓，并绘制两组末相碎屑，实传第一张母图和两张身份参考。第三张青玉分裂原画承接两张新母图及原有云水玉砖。三次均走内置 ImageGen，宿主未披露模型和画质。 [初稿与实际输入](break-master.png.generation.json) · [站姿和碎屑实传回执](geometry-master.png.generation.json) · [青玉分裂实传回执](jade-separated.png.generation.json)

在仓库根运行 `python -B assets/maps/spring-native-treasure-break-props-v1/prepare.py --check --fixture` 可以复核原包内四个路径、正式十帧、隔离安装、重复应用、已装字节与恢复。 [按固定原包复验](treasure-fixture-overlay-v1/fixture-receipt.json)

四条路径已装入指定客户端并逐帧读回。25 个实际涉及的地图文件仍与固定来源逐字节一致。 [原生安装回执](installation-receipt.json)
