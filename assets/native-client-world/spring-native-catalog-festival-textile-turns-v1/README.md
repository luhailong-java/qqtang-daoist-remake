# 春节衣料的分件视向

[透明总原画](master.png)是四行三列。各行从左到右绘制东、北、南三向。西向沿用原生侧向镜像。[生成回执](generation.json)记录实际传入的四张商城原画，[切片清单](cel-evidence.json)记录每张成图在母图中的坐标。

| 商品 | 实际参考 | 原画切片 | 对局分件与原生预览 |
| --- | --- | --- | --- |
| 1891 湖绸舞衣 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-081.png) | [东](views/1891/east.png) · [北](views/1891/north.png) · [南](views/1891/south.png) | 腰绸和软靴在原生帧中并列摆动。[侧向斜结](panels/1891/east.png) · [后片绸尾](panels/1891/north.png) · [正向领片](panels/1891/south.png) · [站立](1891/stand-contact.png) · [行走](1891/walk-contact.png) |
| 2279 墨玫绢身裙 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-358.png) | [东](views/2279/east.png) · [北](views/2279/north.png) · [南](views/2279/south.png) | [原生站走、附加裙摆和回执](../spring-native-black-rose-dress-v1/README.md) |
| 4320 霜缎肩披 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-292.png) | [东](views/4320/east.png) · [北](views/4320/north.png) · [南](views/4320/south.png) | 三向分别裁绘绒领和披片。[斜向拖片](panels/4320/east.png) · [后向霜襟](panels/4320/north.png) · [正面金扣](panels/4320/south.png) · [站立](4320/stand-contact.png) · [行走](4320/walk-contact.png) |
| 4567 杏花小兜 | [商城原画](../../native-client-ui/cladorn-extra-v1/painted-cells/class-327.png) | [东](views/4567/east.png) · [北](views/4567/north.png) · [南](views/4567/south.png) | 侧向线结和背向织带分别挂载。[侧兜](panels/4567/east.png) · [背向织结](panels/4567/north.png) · [正向杏花](panels/4567/south.png) · [站立](4567/stand-contact.png) · [行走](4567/walk-contact.png) |

通过验收的三款均保持原有帧结构、画布、像素模式、重复帧和侧向镜像。隔离环境验证安装、重复应用与恢复。[原生清单](manifest.json) · [分件清单](panel-evidence.json) · [装配回执](fixture-receipt.json)
