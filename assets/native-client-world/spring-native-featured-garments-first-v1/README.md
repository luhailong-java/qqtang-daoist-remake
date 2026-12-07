# 商城精选衣装的四向站走

四套衣装用于地图角色的覆衣层。每张母图使用同编号原创商城原画确认造型、配色与饰件，使用已装配的云庭法袍母图确认地图衣层的透视与尺寸。实际输入路径及哈希保存在各件的 `master.png.generation.json`。

| 衣装 | 四向原画 | 原生叠放 |
| --- | --- | --- |
| 13013 赤羽披衣，羽肩与绶带随步幅摆动 | [母图](13013/master.png) | [站立](13013/stand-contact.png) · [行走](13013/walk-contact.png) |
| 13006 青玉巡衣，深青布、铜扣、玉带 | [母图](13006/master.png) | [站立](13006/stand-contact.png) · [行走](13006/walk-contact.png) |
| 4698 桃蝶华服，粉绢蝶翼与多层瓣裙 | [母图](4698/master.png) | [站立](4698/stand-contact.png) · [行走](4698/walk-contact.png) |
| 4697 海纹夏衣，蓝白纹与腰花 | [母图](4697/master.png) | [站立](4697/stand-contact.png) · [行走](4697/walk-contact.png) |

8 条原生资源共 180 个帧位。按固定配置的站立和行走深度将衣层叠到关羽的原生尺寸预览中。备用视角保持母图，实际镜像按原生使用关系导出。保留原始时间相关数据、帧窗、坐标、复帧和镜像，分别使用原有 RGB565/A32 与 BGRA8 容器。隔离副本通过装配、读回、重复安装与逐字节恢复。预览角色采用行走衣身帧用于对照挂点，站立时的实时走查待验收。 [商城路由与帧证据](render-evidence.json) · [试装与恢复](fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 运行复验。

```powershell
python -B assets/native-client-world/spring-native-featured-garments-first-v1/prepare.py --check --fixture
```
