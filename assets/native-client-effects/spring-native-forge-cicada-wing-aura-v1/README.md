# 第三种翅膀锻造光效

`wing3` 读入六色、三条方向路径共 18 个配方。红绿配方使用暖色膜翼，白黑蓝紫配方使用可染的亮翼脉。无后缀配方保留双翼，左、右配方共用单翼原画并使用原有 X 轴镜像。光迹使用项目碧玉蝉翼原画，单侧翅膜经过旋转和叠放重新制作收展。

| 原生图元 | 用途 | 逐帧回读 |
| --- | --- | --- |
| `magic0162.img` | 双翼暖色轮廓 | [00](frames/162/00.png) · [01](frames/162/01.png) · [02](frames/162/02.png) · [03](frames/162/03.png) · [04](frames/162/04.png) · [05](frames/162/05.png) · [06](frames/162/06.png) · [07](frames/162/07.png) · [08](frames/162/08.png) · [09](frames/162/09.png) · [10](frames/162/10.png) · [11](frames/162/11.png) |
| `magic0163.img` | 双翼可染翼脉光 | [00](frames/163/00.png) · [01](frames/163/01.png) · [02](frames/163/02.png) · [03](frames/163/03.png) · [04](frames/163/04.png) · [05](frames/163/05.png) · [06](frames/163/06.png) · [07](frames/163/07.png) · [08](frames/163/08.png) · [09](frames/163/09.png) · [10](frames/163/10.png) · [11](frames/163/11.png) |
| `magic0172.img` | 单翼暖色轮廓，左轨镜像 | [00](frames/172/00.png) · [01](frames/172/01.png) · [02](frames/172/02.png) · [03](frames/172/03.png) · [04](frames/172/04.png) · [05](frames/172/05.png) · [06](frames/172/06.png) · [07](frames/172/07.png) · [08](frames/172/08.png) · [09](frames/172/09.png) · [10](frames/172/10.png) · [11](frames/172/11.png) |
| `magic0173.img` | 单翼可染翼脉光，左轨镜像 | [00](frames/173/00.png) · [01](frames/173/01.png) · [02](frames/173/02.png) · [03](frames/173/03.png) · [04](frames/173/04.png) · [05](frames/173/05.png) · [06](frames/173/06.png) · [07](frames/173/07.png) · [08](frames/173/08.png) · [09](frames/173/09.png) · [10](frames/173/10.png) · [11](frames/173/11.png) |

48 个位置保留 100 毫秒选帧、原生挂点、RGB 染色及 A5、A8、A32 透明度。原版与现有客户端包副本通过隔离安装、逐帧读回、重复安装和恢复。原生客户端实际人物叠放和观感待验收。 [碧玉蝉翼原画](../../items/wing-adornments/spirit-wings-a/133-jade-cicada-wings.png) · [同源装备团队安装证据](../../native-client-world/spring-native-jade-cicada-wings-v1/README.md) · [六色与方向](native-review.png) · [时间轴](timeline-preview.png) · [逐帧证据](art-evidence.json) · [原版基底回执](forge-wing3-fixture-v1/fixture-receipt.json) · [客户端包副本回执](forge-wing3-live-v1/fixture-receipt.json)
