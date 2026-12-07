# 扈三娘原生胜利、退场和落败

Role18 的默认衣层 `11801` 有三条原生胜负动作，共 22 个非空帧位。胜利保留 11 个帧位，前五拍屈膝蓄力，第 5–8 帧离地，最后回到站姿。腾起时足底保留原生 y73–78，落地为 y81。扈三娘保留玉冠、双辫、朱绦和绿金甲，双刀在动作中收起。 [原生尺寸预览](preview.png) · [配置及路径证据](routing-evidence.json)

| 原画 | 游戏用途和实际参考 |
| --- | --- |
| [胜利十格](win-master.png) | 接入 `cloth11801_win.img`，末帧重复首帧。实际传入[扈三娘母图](../../../characters/classics-masters-v1/hu-sanniang/master-rgba.png)和[孙尚香原生结算母图](../classics-sun-shangxiang-native-results-v1/master.png)。 [逐图回执](win-master.png.generation.json) |
| [玉云退场三格](die-master.png) | 接入 `cloth11801_die.img` 的九个非空位置。画稿中的冠环单独配准到头顶，角色从闭目团云过渡到云尾拉长，随原生偏移上升。原生末空帧保留。实际传入扈三娘母图和[诸葛亮玉云退场母图](../classics-zhuge-liang-native-departure-v1/master-v1.png)。 [逐图回执](die-master.png.generation.json) |
| [落败双相](lose-master.png) | 接入 `cloth11801_lose.img` 的两个位置，保留低头短泪与抬肩长泪。实际传入扈三娘母图和[武松双相哭泣母图](../classics-wu-song-native-results-v1/loss-master.png)。 [逐图回执](lose-master.png.generation.json) |

退场的九个窗口保持原生上升和明暗节奏，最后可见帧躯干目标 Alpha 为 24。画窗、偏移、原生容器与非像素字节均核对。固定源包夹具已完成隔离安装、解包读回、重复安装和字节级恢复，实机节拍与画面待目验。内置图像工具实际型号和画质未披露。 [装配清单](stock-overlay/manifest.json) · [离线夹具回执](stock-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-hu-sanniang-native-results-v1/prepare.py --check --fixture
```
