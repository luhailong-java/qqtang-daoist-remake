# 孙尚香原生胜利与落败动作

Role8 默认衣层 `10801` 已离线装配三条原生结算路径，覆盖 22 个帧位。胜利动作从收手、举手致礼过渡到亮弓和挥弓收势。落败和原生败退使用两种哭泣姿势，分别表现低头垂泪和闭眼流泪。 [原生帧预览](preview.png) · [衣层路径与配置取证](routing-evidence.json)

| 画稿 | 实际参考与用途 |
| --- | --- |
| [透明动作母图](master.png) | [孙尚香原创主图](../../../characters/classics-masters-v1/sun-shangxiang/master-rgba.png) 提供高马尾、红金铠甲、玉青腰带和弓。 [小乔结算母图](../classics-diao-xiao-native-results-v1/xiao-qiao/master.png) 提供道家 Q 版笔触、游戏镜头和结算姿态的幅度。两图按这个顺序传入内置图像工具。 [实际输入和生成回执](master.png.generation.json) · [提交提示](prompt.txt) |
| [胜利帧 0](win/00.png) 至 [帧 13](win/13.png) | 母图前 13 格用于举手、致礼、眨眼、收手、亮弓与短幅挥弓。末帧重复第 10 帧，沿用原生顺序及脚底 y81、y83。 |
| [败退](die/00.png) 与 [落败](lose/00.png) | 母图第 14 格和第 15 格用于垂泪和闭眼流泪。两条原生路径均以 A、B、A、B 排列，保持原源包的字节等同关系。 |

导出按足底对齐并等比缩放。保存了全部原生窗口、偏移、复帧和非像素字节。固定源包及 6,049 条资源的装配快照均通过隔离安装、解包读回、重复安装和字节级恢复。现有灰阶伴随版本、独立 `_cry` 和客户端播放观感待实机核验。 [固定源包回执](stock-overlay/fixture-receipt.json) · [装配快照回执](patched-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sun-shangxiang-native-results-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-sun-shangxiang-native-results-v1/prepare.py --check --fixture --base-data $verifiedSnapshotData
```
