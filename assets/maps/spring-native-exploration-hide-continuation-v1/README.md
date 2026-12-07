# 探索地图两件遮蔽物触发

两项原生注册为 `canHide=1`，有各自的站立图号、同编号的触发资源和有效地图放置。两件共 12 帧，覆盖 11 张地图、51 个放置点。

| 道具 | 原生读回帧 | 画面用途 |
| --- | --- | --- |
| 16104 露耳叠叶 | [耳尖](16104/trigger-00.png) · [叶身偏移](16104/trigger-01.png) · [回位](16104/trigger-02.png) · [再次偏移](16104/trigger-03.png) · [探出](16104/trigger-04.png) · [停留](16104/trigger-05.png) · [停留延续](16104/trigger-06.png) | 叶身摇动，兔灵从主叶后探出。16104 与 16112 的固定源触发容器逐字节相同，两件站姿各自保留。沿用[叠叶原创触发母稿](../spring-native-active-trigger-finish-v1/leaf-hide-master.png)和[对应的实传参考记录](../spring-native-active-trigger-finish-v1/leaf-hide-master.png.generation.json)。 |
| 16114 空心树门 | [初始站姿](16114/trigger-00.png) · [轻向左](16114/trigger-01.png) · [向左摆幅最大](16114/trigger-02.png) · [回弹](16114/trigger-03.png) · [向右回落](16114/trigger-04.png) | 叶冠偏转时露出门洞。底部沿原生位置接地。使用[该对象原有 v3 画稿](../exploration/pieces/16114-exploration-v3.png)和[来源记录](../exploration/pieces/16114-exploration-v3.png.source.json)配准，复用已接入的原创站姿作为第一帧。 |

[原生读回拼图](native-contact.png) · [逐帧与绑定证据](art-evidence.json) · [安装夹具回执](exploration-hide-fixture-v1/fixture-receipt.json)

原生尺寸、偏移和非像素字节保持一致。两档透明阈值的读回边界均与固定源相合，覆盖像素差最大 8.564%。独立安装夹具通过预检、读回、重复安装和恢复。触发时机仍待实机验证。
