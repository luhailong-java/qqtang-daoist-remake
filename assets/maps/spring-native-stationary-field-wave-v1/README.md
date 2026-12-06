# 原生地图常驻摆件

12 件原有原创摆件已按原生帧窗口导出，覆盖 137 张地图的物件层，共 1,726 处放置。固定注册表中，这组图元继承 `LifeTime=-1`、`canMove=0`、`canDoSpecial=0`。每件在源索引中有一条单帧站立资源。 [原生尺寸预览](native-contact.png) · [源图、地图与帧规格](source-geometry.json)

| 图元 | 原创画稿 | 原生读回帧 | 地图和放置次数 |
| --- | --- | --- | ---: |
| 2007 雪松 | [站立原画](../snow/pieces/2007-snow-v1.png) | [雪松](2007/native-00.png) | 21 张，424 处 |
| 4005 矿晶小车 | [站立原画](../mine/pieces/4005-mine-v1.png) | [矿晶小车](4005/native-00.png) | 21 张，322 处 |
| 3010 金花盆栽 | [站立原画](../town/pieces/3010-shrub.png) | [金花盆栽](3010/native-00.png) | 25 张，247 处 |
| 6007 石块小车 | [站立原画](../field/pieces/6007-field-v1.png) | [石块小车](6007/native-00.png) | 14 张，189 处 |
| 6010 红果树 | [站立原画](../field/pieces/6010-field-v1.png) | [红果树](6010/native-00.png) | 27 张，169 处 |
| 2006 雪屋 | [站立原画](../snow/pieces/2006-snow-v1.png) | [雪屋](2006/native-00.png) | 19 张，78 处 |
| 2040 雪地灌木 | [站立原画](../snow/pieces/2040-snow-v1.png) | [雪地灌木](2040/native-00.png) | 3 张，58 处 |
| 9009 白石井 | [站立原画](../pig/pieces/9009-stone-well-v2.png) | [白石井](9009/native-00.png) | 16 张，50 处 |
| 17051 蓝玉果丛 | [站立原画](../common/pieces/17051-jade-berry-shrub.png) | [蓝玉果丛](17051/native-00.png) | 7 张，50 处 |
| 17074 木栅 | [站立原画](../common/pieces/17074-short-wood-fence.png) | [木栅](17074/native-00.png) | 3 张，49 处 |
| 5012 海珊瑚摆件 | [站立原画](../water/pieces/5012-water-v1.png) | [海珊瑚摆件](5012/native-00.png) | 11 张，46 处 |
| 13071 金色箭牌 | [站立原画](../machine/pieces/13071-gold-arrow-round.png) | [金色箭牌](13071/native-00.png) | 3 张，44 处 |

沿用 12 张原画，各条导出记录可追溯到其来源和实际生成回执。编码后保留原始 68 字节帧头、窗口、偏移和透明通道。两档可见轮廓边界偏移均不超过 1 像素，面积变化均在 12% 内。实测指定客户端目录中的 137 个地图文件与固定来源逐字节相同。 [导出清单](manifest.json) · [隔离安装与回滚回执](stationary-field-fixture-overlay-v1/fixture-receipt.json)

## 本批筛选结果

| 图元 | 需继续核对 |
| --- | --- |
| 1004、2041、3008、3009、17055 | 原创窗口注册未通过，涉及轮廓比例或可见面积 |
| 4041、4042、4045、4044、4043、4040、4048、4047 | 矿洞边界组合需核查相邻铺接 |
| 15001、15023、15019、4036、4034、2028、4038、4032 | 大面积铺底需核查平铺接缝 |
| 5010、1008、2004、10014 | 固定资源包存在触发帧，需核查触发路径和完整动作 |

实际客户端显示、遮挡和用户实机验收待核对。

```powershell
python -B assets/maps/spring-native-stationary-field-wave-v1/prepare.py --check --fixture
```
