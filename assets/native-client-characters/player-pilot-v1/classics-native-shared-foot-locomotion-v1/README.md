# 共用站走足层的中性暗布鞋底

原创绘制 `foot1_stand.img`、`foot1_walk.img`、`foot2_stand.img`、`foot2_walk.img` 的暗布鞋和低调鞋底。两组各有四向站立及四个方向各六个步态帧位，共 56 位。两组采用各自的原生配准窗口。逐帧保持原生脚步透明度、偏移、镜像与复帧，色彩来自新绘。 [四向原画预览](native-contact.png) · [原生帧窗和复用记录](render-evidence.json)

指定客户端按有效 `.cfg` 或 `.ini` 读出 `foot1` 的 10 个和 `foot2` 的 8 个消费者。依原生层序对 18 个默认造型合成了 544 个位置，包括关羽与孙悟空的附加背层站姿相位。各合成的 A32 轮廓新增及缺失像素均为 0，变化限于足层窗口。Role12 的基础造型会显示出共享暗色足底，保留了现有轮廓。技术比较存于本机 `.artifacts/native-shared-foot-review/`，含诸葛亮、武松、唐僧、孙尚香的四方向对照。实机动画节拍和穿脱鞋饰时的显示仍待验收。 [共用足层原始尺寸及消费者证据](../../../../docs/CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.md)

固定包与客户端 `ba5a13ce` 索引快照均做了隔离安装、逐资源读回、重复安装和逐字节恢复。 [固定包夹具](shared-foot-stock-v1/fixture-receipt.json) · [指定客户端快照夹具](shared-foot-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-native-shared-foot-locomotion-v1/prepare.py --check --fixture
```
