# 诸葛亮原生对局退场

诸葛亮闭眼收扇，云袍下缘凝成玉云，冠上的青玉小环随本体逐段上升并隐去。原生 Role20 使用 `actDie=6`，以站立衣层编号 `12001` 加动作后缀生成 `object/cloth/cloth12001_die.img`。配置中的 `12005` 为动作启用值。 [加载与角色证据](routing-evidence.json) · [原生尺寸两倍预览](preview.png)

| 帧位 | 画面 | 原生窗左上偏移 |
| --- | --- | --- |
| [0](frames/frame-00.png)、[1](frames/frame-01.png) | 闭眼凝云 | `(24,78)`、`(23,74)` |
| [2](frames/frame-02.png)、[3](frames/frame-03.png)、[4](frames/frame-04.png) | 连续上升，脸与环分别退淡 | `(22,69)`、`(22,64)`、`(22,59)` |
| [5](frames/frame-05.png)、[6](frames/frame-06.png)、[7](frames/frame-07.png)、[8](frames/frame-08.png) | 尾云伸展，画面逐相消隐 | `(22,53)`、`(22,48)`、`(22,43)`、`(22,38)` |
| 9 | 原生空帧 | 0×0，保留原空记录字节 |

声明画布为 85×142。九个非空位保留原生像素模式、位置、窗口与非像素字节。原画的三个姿势按原帧窗居中缩放，横向缩放最多约为纵向的 1.30 倍。退淡幅度分别取自固定源的躯干和冠环 Alpha 样本，颜色沿用本项目青玉和暖绢，随动作逐相转淡。 [逐帧窗口和像素记录](stock-overlay/manifest.json)

回放按 95 毫秒等时看图，末空帧保留 250 毫秒供审阅。固定原包及隔离装配包通过试装、解包读回、重复安装与恢复。正式节拍、触发与用户目验待验。 [单次回放](preview.apng) · [固定包夹具](stock-overlay/fixture-receipt.json) · [装配包夹具](verified-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-departure-v1/prepare.py --check --fixture
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-d0d482d8'
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-departure-v1/prepare.py --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
```

[透明母图](master-v1.png) · [实际参考与用途](REFERENCE_IMAGES.md) · [提交回执](submission-v1.json) · [工具结果](result-v1.json) · [模型与图像证据](master-v1.png.generation.json)
