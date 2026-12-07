# 武松原生胜利、退场与落败

武松使用 Role7 的 `cloth10701_win.img`、`cloth10701_die.img` 和 `cloth10701_lose.img`。胜利从抱拳睁眼、含笑闭眼过渡到两枚玉心从腕侧向外、向上浮起。两张哭泣姿势表现屈膝低头和抬头抽泣，分别绘有短泪和长泪。沿用武松的蓝巾、木珠、玉护腕、朱绦和虎纹腰裳，双刀在结算中收起。 [原生尺寸预览](preview.png) · [角色绑定和资源键](routing-evidence.json)

| 原画 | 游戏用途与实际参考 |
| --- | --- |
| [胜利六格](win-master.png) | 进入原生 `0,1,0,1,0,2,3,4,5` 九个帧位。末格两枚玉心分切并放入原生两侧特效空间。实际输入为[武松角色母图](../../../characters/classics-masters-v1/wu-song/master-rgba.png)和[唐僧胜利母图](../classics-tang-seng-native-results-v1/win-master.png)。 [逐图回执](win-master.png.generation.json) |
| [双相哭泣](loss-master.png) | 退场与落败各四帧，按 `0,1,0,1` 重复，两份编码逐字节相同。实际输入为[武松角色母图](../../../characters/classics-masters-v1/wu-song/master-rgba.png)和[唐僧哭泣母图](../classics-tang-seng-native-results-v1/loss-master.png)。 [逐图回执](loss-master.png.generation.json) |

内置生图两张均保留真实透明通道，宿主未披露实际模型与画质。17 个原生帧位保留固定画窗、偏移、游戏接地线和重复关系。三条注册资源通过固定源包的隔离安装、重复应用、逐帧读回和精确还原。实机节拍与画面待目验。 [装配清单](stock-overlay/manifest.json) · [隔离回执](stock-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-wu-song-native-results-v1/prepare.py --check --fixture
```
