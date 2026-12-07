# 孙尚香与扈三娘原生等待及机关触发

孙尚香 Role8 使用默认衣层 `10801`，扈三娘 Role18 使用 `11801`。孙尚香 INI 和 CFG 的默认衣层与启用值一致。扈三娘由 INI 登记。等待行槽代码为 11，触发为 2，两位角色各自独占这两条衣层路径。 [固定源路由](stock-overlay/routing-evidence.json)

| 原画、用途与原生预览 | 实际传入的参考 |
| --- | --- |
| [孙尚香等待八格](sun-shangxiang-wait-master.png)用于眨眼、取弓、持弓转手和回稳，装入 10 帧。 [原生图册](sun-shangxiang/wait-native-contact.png) · [逐图回执](sun-shangxiang-wait-master.png.generation.json) | [孙尚香母图](../../../characters/classics-masters-v1/sun-shangxiang/master-rgba.png) · [铁扇公主等待](../classics-iron-fan-native-actions-v1/wait-master.png) |
| [孙尚香触发十三格](sun-shangxiang-trigger-master.png)用于戒备、抽身、腾起和落地蹲伏，装入 23 帧。 [原生图册](sun-shangxiang/trigger-native-contact.png) · [逐图回执](sun-shangxiang-trigger-master.png.generation.json) | [孙尚香母图](../../../characters/classics-masters-v1/sun-shangxiang/master-rgba.png) · [铁扇公主触发](../classics-iron-fan-native-actions-v1/trigger-master.png) |
| [扈三娘等待十五格](hu-sanniang-wait-master.png)用于眨眼、取刀、低位转腕与收刀，装入 20 帧。 [原生图册](hu-sanniang/wait-native-contact.png) · [逐图回执](hu-sanniang-wait-master.png.generation.json) | [扈三娘母图](../../../characters/classics-masters-v1/hu-sanniang/master-rgba.png) · [铁扇公主等待](../classics-iron-fan-native-actions-v1/wait-master.png) |
| [扈三娘触发十五格](hu-sanniang-trigger-master.png)用于侧倾、缩身、腾起和落地，装入 23 帧。 [原生图册](hu-sanniang/trigger-native-contact.png) · [逐图回执](hu-sanniang-trigger-master.png.generation.json) | [扈三娘母图](../../../characters/classics-masters-v1/hu-sanniang/master-rgba.png) · [铁扇公主触发](../classics-iron-fan-native-actions-v1/trigger-master.png) |

两张触发母图按实际透明区切格。扈三娘触发第一列的上一格靴底与下一格冠尖的柔边相邻，按像素行 273 分切，保留两边实色轮廓。孙尚香等待首稿带半透明底，使用同两张实际参考重绘后才进入装配。宿主未披露实际模型与画质。

四条资源共 76 个帧位，全部保留原生画窗、偏移与复帧。固定原包的隔离安装、重复应用、解包读回和逐字节恢复已验证。客户端实机节拍与画面待目验。 [装配清单](stock-overlay/manifest.json) · [隔离夹具回执](stock-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sun-hu-native-wait-trigger-v1/prepare.py --check --fixture
```
