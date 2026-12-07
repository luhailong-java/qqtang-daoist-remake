# 女儿国国王原生衣层五项动作

女儿国国王沿用凤冠、朱花钿、粉金绢袖和青玉如意。固定客户端中的 Role19 是以下五条普通衣层路径的唯一默认使用者。原生路由按站姿编号 `11901` 拼接动作后缀，配置的其他编号用于启用各动作。 [路由与配置证据](routing-evidence.json)

| 读取动作 | 原生帧位 | 表现与预览 |
| --- | ---: | --- |
| [`cloth11901_win.img`](win/cloth11901_win.img) | 10，均为独立画面 | 抬袖见礼、偏头微笑、放袖收势，脚底 y81。 [原生预览](win/preview.png) |
| [`cloth11901_lose.img`](lose/cloth11901_lose.img) | 2 | 抱如意低身，青泪在脸两侧下淌，细粗形态保持画面差异。 [原生预览](lose/preview.png) |
| [`cloth11901_die.img`](die/cloth11901_die.img) | 9 个可见位、1 个空位 | 云尾托身上升，青玉环与本体逐位淡去。声明画布 85×142，末位空记录逐字节沿用。 [原生预览](die/preview.png) · [等时审阅回放](die/preview.apng) |
| [`cloth11901_trigger.img`](trigger/cloth11901_trigger.img) | 23，含 15 种独立画面 | 收袖、数次小幅提身、第 20 位腾起，最后两相坐落。五列三行的实际原画按留白重设分割，保留源重复关系。 [原生预览](trigger/preview.png) |
| [`cloth11901_wait.img`](wait/cloth11901_wait.img) | 10，含 7 种独立画面 | 静立、抬袖掩嘴、打盹，最后复用原生起势位置。脚底 y81。 [原生预览](wait/preview.png) |

读回校验覆盖全部帧窗、偏移、声明画布、像素模式、非像素字节与确切复帧关系。固定源里另有与 `_lose` 字节相同的独立 `_cry`；四条 `_m` 伴随变体的选取和独立 `_cry` 的触发均待验证。原生动作触发、速度和用户目验待确认。

五项均以固定原包和与心形足迹联合读回匹配的装配副本进行隔离试装、解码读回、重复安装和字节级恢复。 [胜利回执](win/verified-overlay/fixture-receipt.json) · [落败回执](lose/verified-overlay/fixture-receipt.json) · [退场回执](die/verified-overlay/fixture-receipt.json) · [触发回执](trigger/verified-overlay/fixture-receipt.json) · [等待回执](wait/verified-overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-characters/player-pilot-v1/classics-queen-native-actions-v1/prepare.py'
$base = '.artifacts/online-art-20261206/heart-pair-readonly-base'
$receipt = '.artifacts/online-art-20261206/heart-pair-footprints-live-combined.json'
foreach ($action in @('win', 'lose', 'die', 'trigger', 'wait')) {
    python -B $script $action --check --fixture
    python -B $script $action --check --fixture --base-data $base --base-receipt $receipt
}
```

[逐图实际参考与宿主回执](REFERENCE_IMAGES.md)
