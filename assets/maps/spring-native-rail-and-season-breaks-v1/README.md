# 推箱车、集市木桶和冰纹板破坏动作

五条爆毁资源的 14 个帧位已按原生尺寸、偏移和顺序导出。实际地图布置对应 35 个文件。 [原生像素总览](native-contact.png) · [逐帧摆位和透明轮廓](art-evidence.json) · [安装读回](installation-receipt.json)

| 对局物件 | 实际原生图 |
| --- | --- |
| 14111 青底金板推箱车 | [板角裂开](14111/die-00.png) · [金板掀起](14111/die-01.png) |
| 14112 蓝底金板推箱车 | [板面开裂](14112/die-00.png) · [上板斜断](14112/die-01.png) |
| 14113 青蓝双环推箱车 | [双环间裂开](14113/die-00.png) · [单环与车角离位](14113/die-01.png) |
| 9010 集市铜箍绿木桶 | [细裂](9010/die-00.png) · [桶盖松动](9010/die-01.png) · [桶身裂开](9010/die-02.png) · [桶箍和木片散落](9010/die-03.png) |
| 2015 冰雪纹板 | [细裂](2015/die-00.png) · [错位](2015/die-01.png) · [断开](2015/die-02.png) · [冰片落下](2015/die-03.png) |

[推箱车起稿](rail-master.png)和[车体切片母版](rail-cutout-master.png)延续[已装原画](approved-props-contact.png)中的三种车身。[碎片母版](debris-master.png)取车体切片和已交付田野碎片为实际参考，配准时将三个碎片独立铺到原生窗口的边缘。[木桶和冰板母版](barrel-ice-master.png)用同一套原画参考。冰板末帧只在六行上缘压低微弱霜粒，保留结实体的高透明度可见范围。[冰片补稿](ice-dispersed-master.png)作为冰面机器人碎片的实际生成参考。每张母图带独立提示词及生成回执。

使用 `python assets/maps/spring-native-rail-and-season-breaks-v1/prepare.py --check --fixture` 重放原生编码、隔离安装、重复应用和恢复。
