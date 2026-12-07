# 第五种翅膀锻造光效

`wing5` 的六色、三条方向路径共用四个原生资源。整体使用丹羽凤翼的原有成对画稿。左右使用同一单翼，左侧按原配方沿 X 轴翻转。羽片从展翅、半合到收翅再打开，保留原画的如意卷底和原生 RGB 染色、缩放及透明度关键帧。

| 原生图元 | 用途 | 逐帧回读 |
| --- | --- | --- |
| `magic0156.img` | 红绿配方的整对金羽 | [00](frames/156/00.png) · [01](frames/156/01.png) · [02](frames/156/02.png) · [03](frames/156/03.png) · [04](frames/156/04.png) · [05](frames/156/05.png) · [06](frames/156/06.png) · [07](frames/156/07.png) · [08](frames/156/08.png) · [09](frames/156/09.png) · [10](frames/156/10.png) · [11](frames/156/11.png) |
| `magic0157.img` | 白黑蓝紫配方的整对金羽，与 156 共用画面 | [00](frames/157/00.png) · [01](frames/157/01.png) · [02](frames/157/02.png) · [03](frames/157/03.png) · [04](frames/157/04.png) · [05](frames/157/05.png) · [06](frames/157/06.png) · [07](frames/157/07.png) · [08](frames/157/08.png) · [09](frames/157/09.png) · [10](frames/157/10.png) · [11](frames/157/11.png) |
| `magic0176.img` | 红绿配方的单侧凤羽，左侧由配方镜像 | [00](frames/176/00.png) · [01](frames/176/01.png) · [02](frames/176/02.png) · [03](frames/176/03.png) · [04](frames/176/04.png) · [05](frames/176/05.png) · [06](frames/176/06.png) · [07](frames/176/07.png) · [08](frames/176/08.png) · [09](frames/176/09.png) · [10](frames/176/10.png) · [11](frames/176/11.png) |
| `magic0177.img` | 白黑蓝紫配方的单侧凤羽，与 176 共用画面 | [00](frames/177/00.png) · [01](frames/177/01.png) · [02](frames/177/02.png) · [03](frames/177/03.png) · [04](frames/177/04.png) · [05](frames/177/05.png) · [06](frames/177/06.png) · [07](frames/177/07.png) · [08](frames/177/08.png) · [09](frames/177/09.png) · [10](frames/177/10.png) · [11](frames/177/11.png) |

四条路径共 48 个位置，其中 24 张不同画面。两对原生资源的逐字节相同关系延续到新画，原有配方仍按 100 毫秒选帧。原生 A5 全直方图、A8／A32 可见窗与有符号挂点逐帧对照。深浅底六色与展收轮廓已目检，角色前后叠放和实机播放待验收。 [六色和左右顺序](native-review.png) · [原生时间轴](timeline-preview.png) · [逐帧证据](art-evidence.json)

实际使用已安装丹羽凤翼的全分辨率原创姿态，按光效资源合成暖金亮羽。 [双翼展开](../../items/wing-adornments/world-147/sprites/04-candidate.png) · [双翼半合](../../items/wing-adornments/world-147/sprites/05-candidate.png) · [双翼收起](../../items/wing-adornments/world-147/sprites/06-candidate.png) · [单翼展开](../../items/wing-adornments/world-147/sprites/10-candidate.png) · [单翼半合](../../items/wing-adornments/world-147/sprites/09-candidate.png) · [单翼收起](../../items/wing-adornments/world-147/sprites/08-candidate.png) · [原版基底回执](forge-wing5-fixture-v1/fixture-receipt.json) · [客户端包副本回执](forge-wing5-live-v1/fixture-receipt.json)
