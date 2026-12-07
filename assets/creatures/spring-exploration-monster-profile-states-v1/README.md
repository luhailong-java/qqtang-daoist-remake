# 赤陶罐妖与云角玉犀左右侧动作

赤陶罐妖（30005）和云角玉犀（30014）各有向左、向右两组正侧动作。每组依次为静立、行走 A、行走 B、蓄势、攻击接触、受击和倒地。两侧画稿各自描绘当侧的陶器磨损、云纹和武器遮挡，配合已有前后三分之四视图构成四个原创转面。 [112 像素对照](four-view-112px.png) · [64 像素对照](four-view-64px.png)

| 角色 | 左侧正视图 | 右侧正视图 | 两侧同步回放 | 生成记录 |
| --- | --- | --- | --- | --- |
| 赤陶罐妖 | [透明图集](jar-left-profile-atlas.png) | [透明图集](jar-right-profile-atlas.png) | [APNG](jar-profiles-preview.apng) | [源稿](jar-master.png) · [回执](jar-master.png.generation.json) |
| 云角玉犀 | [透明图集](rhino-left-profile-atlas.png) | [透明图集](rhino-right-profile-atlas.png) | [APNG](rhino-profiles-preview.apng) | [源稿](rhino-master.png) · [回执](rhino-master.png.generation.json) |

每张输出图集为 1536 × 768 RGBA，共四列两行。图块为 384 × 384，右下空格保留，地面锚点为左上坐标 `(192, 361)`。清单记录每帧原稿裁切范围、图集位置、接地点、112 和 64 像素的轮廓统计及源图校验值。两份 APNG 使用原创动作的预览节奏。内置入口实际采用的图像模型版本与画质档位由宿主管理，工具结果未披露这两个字段。 [动作清单](manifest.json)

关卡 1603、1606 的实际 `ImageID`、资源入口、原生方向和帧序仍待对应版本的客户端证据。 [原生绑定证据](../spring-native-npc-world-route-audit-v1/README.md)

在仓库根目录执行以下命令复验切片和播放时序。

```powershell
python -B assets/creatures/spring-exploration-monster-profile-states-v1/prepare.py --check
```
