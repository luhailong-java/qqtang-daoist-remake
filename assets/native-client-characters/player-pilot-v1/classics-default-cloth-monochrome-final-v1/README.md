# 七位角色的原生衣装灰度伴随层

关羽、唐僧、武松、孙尚香、宋江、扈三娘和诸葛亮的 19 条原生 `_m.img` 路径共覆盖 261 个帧位。固定源的冠巾、服饰边缘等灰度区域包围大量透明像素，项目原画以对应的冠巾和衣饰材质派生薄层，保留彩色原画的脸、道具和主体。259 个派生帧的可见像素全部落在对应彩色原画的原生坐标轮廓内。宋江退场的两帧有独立原生窗，以新绘灰度符环保留透空中心。 [路径和帧位证据](classics-default-cloth-monochrome-final-stock-v1/routing-evidence.json)

| 角色 | 资源和逐帧预览 |
| --- | --- |
| 关羽 10101 | [待机](guan-yu/wait/contact.png) · [触发](guan-yu/trigger/contact.png) |
| 唐僧 10601 | [待机](tang-seng/wait/contact.png) · [触发](tang-seng/trigger/contact.png) |
| 武松 10701 | [待机](wu-song/wait/contact.png) · [触发](wu-song/trigger/contact.png) |
| 孙尚香 10801 | [待机](sun-shangxiang/wait/contact.png) · [触发](sun-shangxiang/trigger/contact.png) |
| 宋江 10901 | [待机](song-jiang/wait/contact.png) · [触发](song-jiang/trigger/contact.png) · [胜利](song-jiang/win/contact.png) · [落败](song-jiang/lose/contact.png) · [退场](song-jiang/die/contact.png) |
| 扈三娘 11801 | [待机](hu-sanniang/wait/contact.png) · [触发](hu-sanniang/trigger/contact.png) · [胜利](hu-sanniang/win/contact.png) · [落败](hu-sanniang/lose/contact.png) |
| 诸葛亮 12001 | [待机](zhuge-liang/wait/contact.png) · [触发](zhuge-liang/trigger/contact.png) |

保留静态解析证明的衣层编号、动作标志、原生帧头、帧窗、偏移和重复帧关系。固定包及现有装配包副本通过预检、试装、原生逐帧读回、重复试装和逐字节回退。指定客户端的 19 条路径已全部读回。实际触发条件、原生层的合成表现和播放节奏待实机验收。 [固定包夹具](classics-default-cloth-monochrome-final-stock-v1/fixture-receipt.json) · [装配包夹具](classics-default-cloth-monochrome-final-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-default-cloth-monochrome-final-v1/prepare.py --check --fixture
```
