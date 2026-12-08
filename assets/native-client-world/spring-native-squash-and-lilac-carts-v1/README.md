# 紫晶小车与金南瓜车的原生四向站走

两款车辆按各自商城原画重绘。紫晶车保留浅粉车壳、绿玻璃和金边圆灯。南瓜车增加曲面瓣纹、短卷藤与金边轮毂。正背视角分别绘出进口、车窗和座舱，两款车的轮毂与车灯沿原生六拍变化。 [紫晶车四向](2149/native-contact.png) · [南瓜车四向](2163/native-contact.png)

共四条原生站走路径和 96 个帧位。保留原生画布、帧窗、透明度格式和重复帧。角色面部的两档遮盖复核通过，隔离安装、重复应用和逐字节恢复通过。 [装配清单](lilac-and-squash-loose-transaction-v1/manifest.json) · [逐帧回执](render-evidence.json)

```powershell
python -B assets/native-client-world/spring-native-squash-and-lilac-carts-v1/prepare.py --check --fixture
```
