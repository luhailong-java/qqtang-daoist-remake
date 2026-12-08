# 双灯玉行车、暗鳞云龙和翡翠披衣原画

[四行透明母图](master.png)的三列是东、北、南向。西向按原生镜像。每件实际上传的对应库存画与提示词记录在 [生成回执](generation.json)，[切片凭据](cel-evidence.json)给出母图坐标。

| 商品 | 实际参考 | 三向原画及用途 | 原生结果 |
| --- | --- | --- | --- |
| 4289 双灯玉行车 | [库存图](../../items/surroundings/icons/4289-twin-light-cannon-cart.png) | [侧向履带](views/4289/east.png) · [后向双灯托](views/4289/north.png) · [正向玉灯](views/4289/south.png) | [站走 24 拍](4289/native-contact.png) |
| 4290 墨角灵甲 | [库存图](../../items/surroundings/icons/4290-dark-horn-spirit-armour.png) | [侧向墨角](views/4290/east.png) · [后向护身玉绳](views/4290/north.png) · [正向云金壳](views/4290/south.png) | 此组三向用于造型参考。[原生装配](../spring-native-horn-rover-v1/README.md) |
| 4564 暗鳞云龙 | [库存图](../../items/surroundings/icons/4564-shadow-scale-spirit-dragon.png) | [侧向卷鳞和鬃角](views/4564/east.png) · [后向盘尾](views/4564/north.png) · [正向青玉额扣](views/4564/south.png) | [站走 24 拍](4564/native-contact.png) |
| 4565 翡翠芽纹锦披 | [库存图](../../items/surroundings/icons/4565-jade-sprout-brocade-robe.png) | [侧向折叶](views/4565/east.png) · [后向金线花纹](views/4565/north.png) · [正向绣结](views/4565/south.png) | [独立站立和行走帧](../spring-native-split-surrounding-capes-v1/README.md) |

双灯车和暗鳞云龙保持原生窗口结构、可见顺序、复帧关系和像素编码，逐帧核对两档 Alpha 的乘员面部与衣层接触。四份图包通过隔离安装、重复应用和字节恢复。[装配清单](overlay/manifest.json) · [叠放凭据](render-evidence.json) · [回执](overlay/fixture-receipt.json)
