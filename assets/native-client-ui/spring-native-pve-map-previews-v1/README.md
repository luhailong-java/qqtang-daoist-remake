# 原生探险章节缩略图

原生探险目录的 50 项可选关卡按章节共用 12 张缩略图。本套原创画面为章节风景图，分别以术法庭院、机关作坊、岩窟、峡谷和雪山等地点标识章节。[按客户端原尺寸查看](native-contact.png)

| 原生资源 | 关卡编号与目录名称 | 画面及用途 |
| --- | --- | --- |
| `map/pve1.img` | 1601–1606 魔法王国1 | [灵符果园](decoded/pve1.png)，早春桃梢、朱门和玉庭 |
| `map/pve2.img` | 1607–1611 魔法王国2 | [月符道场](decoded/pve2.png)，暮色月轮和台阶倒影 |
| `map/pve3.img` | 1612–1615 机械王国 | [金轮作坊](decoded/pve3.png)，铜轮、蒸汽和陶瓦管道 |
| `map/pve4.img` | 1616–1622 黑龙王国 | [墨鳞龙隘](decoded/pve4.png)，玄武岩龙形石门和两侧灯火 |
| `map/pve5.img` | 1623–1627 迷之森林 | [松灵迷林](decoded/pve5.png)，青苔、玉门和林间曲路 |
| `map/pve6.img` | 1628–1632 迷之沙漠 | [赤日沙径](decoded/pve6.png)，日照沙丘、风蚀石门与绿洲 |
| `map/pve7.img` | 1633–1636 迷之底 | [地脉灵泉](decoded/pve7.png)，紫岩、玉晶和泉水 |
| `map/pve8.img` | 1637–1639 风暴海湾 | [风暴港](decoded/pve8.png)，潮水、海堤和岸边小祠 |
| `map/pve9.img` | 1640–1642 极昼平原 | [极昼草原](decoded/pve9.png)，杏色长日与开阔草丘 |
| `map/pve10.img` | 1643–1645 怒风峡谷 | [回风峡](decoded/pve10.png)，赭红峡壁和云雾间的石径 |
| `map/pve11.img` | 1646–1648 守望山麓 | [守望山麓](decoded/pve11.png)，山林、玉顶望亭和石阶 |
| `map/pve12.img` | 1649–1650 永冬之颠 | [永冬雪殿](decoded/pve12.png)，冰岭雪阶和朱柱山庙 |

每次生成均实传[邮件风格参考](../../../references/image/current-20261127/01-mail-event.png)、[组队风格参考](../../../references/image/current-20261127/team-ui-v2.png)和[原教程小图](../spring-tutorial-map-previews-v1/contact.png)。三张母图的提示词、实际输入和模型证据各自保存在 [01—04](pve-01-04.png.generation.json)、[05—08](pve-05-08.png.generation.json)、[09—12](pve-09-12.png.generation.json)的回执。逐张原生图的裁切位置及母图散列见[清单](manifest.json)。

前七张原生资源为 150×130 RGB565+A5。其余为 150×125 或 150×126 的 RGBA32。逐张保留 DIMG 的版本、68 字节头、帧窗口、偏移和长度。[源资源合同](source-contract.json)

在仓库根目录运行 `python -B assets/native-client-ui/spring-native-pve-map-previews-v1/prepare.py --check --fixture --verified-on 2026-12-06`，可重放切片、编码、原生解码和隔离安装。隔离回执记录了安装、重复安装和恢复，以及 50 张实际地图、章节目录和不可执行占位文件的字节对照。原生实机观感仍待验收。[隔离夹具回执](fixture-receipt.json)
