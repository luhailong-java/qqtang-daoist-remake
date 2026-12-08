# 春节灵甲、云车和飞翼座驾

[透明母图](master.png)为每件座驾绘制东向、北向和南向各一张。剪裁线经过透明隔带，西向遵循原生镜像。每张实际上传的样式参考和输出文件记录在 [生成回执](generation.json)，[切片清单](cel-evidence.json)给出每张原画的坐标和哈希。

| 商品 | 实际上传的项目参考 | 原画与对局用途 | 四向原生预览 |
| --- | --- | --- | --- |
| 1480 灵甲履带座驾 | [灵甲库存原画](../../items/surroundings/icons/1480-spirit-armour-tank.png) | [侧向履带](views/1480/east.png) · [后向进风口](views/1480/north.png) · [正向玉甲](views/1480/south.png) · [侧](panels/1480/east.png)、[后](panels/1480/north.png)、[正](panels/1480/south.png)三张装配用低座沿 | [24 拍](1480/native-contact.png) |
| 1762 云蛛灵车 | [云蛛库存原画](../../items/surroundings/icons/1762-cloud-spider-cart.png) | [侧向云翘](views/1762/east.png) · [后向车座](views/1762/north.png) · [正向灯舱](views/1762/south.png) | [24 拍](1762/native-contact.png) |
| 2066 朱霞云赛车 | [朱霞库存原画](../../items/surroundings/icons/2066-crimson-cloud-racer.png) | [侧向开放车座](views/2066/east.png) · [后向云尾](views/2066/north.png) · [正向轮轴](views/2066/south.png) | [24 拍](2066/native-contact.png) |
| 2993 桃云飞翼 | [桃云库存原画](../../items/surroundings/icons/2993-peach-cloud-plane.png) | [侧向云翼](views/2993/east.png) · [后向短尾](views/2993/north.png) · [正向桃叶转轮](views/2993/south.png) · [侧](panels/2993/east.png)、[后](panels/2993/north.png)、[正](panels/2993/south.png)三张舱口补片 | [24 拍](2993/native-contact.png) |

四款的八条资源均保留原帧位置、复帧关系和两侧镜像。两档透明度的骑乘叠放逐帧通过，隔离安装、重复应用和还原通过。对局驾驶和触发仍待原生实机走查。[装配清单](overlay/manifest.json) · [逐帧叠放凭据](render-evidence.json) · [安装回执](overlay/fixture-receipt.json)
