# 刘备、孙二娘原生待机和机关触发

Role13 刘备和 Role14 孙二娘分别使用默认站姿衣层 11301 和 11401。固定包中 109 份编号 INI 与 2 份编号 CFG 的检查结果显示，四条普通动作路径各自只有一个默认角色使用。

| 普通衣层 | 原生位置 / 原画姿势 | 画面 |
| --- | --- | --- |
| `cloth11301_wait.img` | 10 / 6 | 刘备双手托礼剑检查，眨眼、低首、呼气，保留原生脚底。 [原生预览](liu-wait/preview.png) · [路径回执](liu-wait/routing-evidence.json) |
| `cloth11301_trigger.img` | 23 / 12 | 刘备收剑、缩肩、蹲起和高跳，最后坐稳。 [原生预览](liu-trigger/preview.png) · [路径回执](liu-trigger/routing-evidence.json) |
| `cloth11401_wait.img` | 7 / 5 | 孙二娘提壶、闭眼呼气、抬空手靠近面颊。 [原生预览](sun-wait/preview.png) · [路径回执](sun-wait/routing-evidence.json) |
| `cloth11401_trigger.img` | 23 / 12 | 孙二娘抱壶缩肩，眼角有短泪点，经跳跃后落座。 [原生预览](sun-trigger/preview.png) · [路径回执](sun-trigger/routing-evidence.json) |

导出的透明 PNG 来自替换后的原生 DIMG 解码。原始画布、画窗、偏移、重复位置、DIMG 帧头和其他非像素字节逐项相等。原生毫秒触发时间与用户目验仍待客户端验证，四条 `_m` 变体仍待确认消费条件。 [固定原包帧注册](source-registration.json)

固定原包及装配基线 `original-result-adventure-isolation-4e9b02c7` 的隔离副本分别执行预检、试装、解包读回、重复安装和恢复。 [刘备待机](liu-wait/verified-overlay/fixture-receipt.json) · [刘备触发](liu-trigger/verified-overlay/fixture-receipt.json) · [孙二娘待机](sun-wait/verified-overlay/fixture-receipt.json) · [孙二娘触发](sun-trigger/verified-overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-characters/player-pilot-v1/classics-liu-sun-native-idle-trigger-v1/prepare.py'
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-4e9b02c7'
foreach ($action in @('liu-wait', 'liu-trigger', 'sun-wait', 'sun-trigger')) {
    python -B $script $action --check --fixture
    python -B $script $action --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
}
```

[逐图生成与实际参考](REFERENCE_IMAGES.md)
