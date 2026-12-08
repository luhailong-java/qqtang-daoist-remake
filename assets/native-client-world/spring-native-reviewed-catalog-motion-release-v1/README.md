# 原生目录的泡泡与换装动作联合装配

各批使用项目原创美术，沿用当前客户端登记的世界路径。四向装备保留可视边界、偏移和帧序。泡泡保留各自的原生阶段。联合装配为每批保留独立的回退位置，并逐帧比对解包像素与审核图。

| 批次 | 原生路径 | 非空帧位 |
| --- | ---: | ---: |
| 279 款泡泡、旅行衣装、玉灵车和 11 套帽饰 | 313 | 1,744 |
| 33 套背饰、16 套翼饰及两款标准扩展泡泡 | 100 | 2,375 |
| 48 套帽饰及 30 套口饰、胸饰 | 156 | 3,412 |

另有两款泡泡用保留原生旧封套的独立安装清单。74 套脚印也通过自己的独立清单覆盖原版存在的世界路径。 [原生脚印](../spring-native-catalog-footprints-motion-v1/README.md) · [扩展泡泡](../spring-native-extended-bubbles-v1/README.md)

固定副本复验使用指定源归档、已审核图稿和以下命令。实机换装组合、对局效果遮挡及播放节奏待验收。 [目录批次](reviewed-catalog-motion-loose-transaction-v1/manifest.json) · [背饰、翼饰及泡泡批次](reviewed-catalog-attachments-loose-transaction-v1/manifest.json) · [头帽及胸口饰批次](reviewed-catalog-wearables-loose-transaction-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-reviewed-catalog-motion-release-v1/prepare.py --check --fixture
python -B assets/native-client-world/spring-native-reviewed-catalog-motion-release-v1/prepare.py --check --fixture --attachments
python -B assets/native-client-world/spring-native-reviewed-catalog-motion-release-v1/prepare.py --check --fixture --wearables
```
