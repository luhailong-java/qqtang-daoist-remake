# 宋江、诸葛亮原生待机和机关触发

宋江占用 Role9，诸葛亮占用 Role20。固定包的 109 份编号 INI 与 2 份编号 CFG 证明，以默认站姿衣层编号寻址的四条普通路径均只有一个默认角色使用。房间和战斗正式客户端内的触发时间与显示待目验。

| 角色与动作 | 普通衣层 | 原生位置 / 原画姿势 | 核对画面 |
| --- | --- | --- | --- |
| 宋江待机 | `cloth10901_wait.img` | 6 / 4 | 抬左侧空手掩口打哈欠，握住卷文书，靴底沿 y81。[原生预览](song-wait/preview.png) · [路径回执](song-wait/routing-evidence.json) |
| 宋江机关触发 | `cloth10901_trigger.img` | 23 / 12 | 绷紧、眯眼、微跳，之后有高跳和两次落座姿势，卷文书始终在手。[原生预览](song-trigger/preview.png) · [路径回执](song-trigger/routing-evidence.json) |
| 诸葛亮待机 | `cloth12001_wait.img` | 16 / 16 | 从正面抬扇，转向屏幕左侧伸扇，收扇回正，靴底沿 y81。[原生预览](zhu-wait/preview.png) · [路径回执](zhu-wait/routing-evidence.json) |
| 诸葛亮机关触发 | `cloth12001_trigger.img` | 23 / 19 | 握扇眯眼防备，起跳后落座，尾帧闭眼稳定。[原生预览](zhu-trigger/preview.png) · [路径回执](zhu-trigger/routing-evidence.json) |

输出 PNG 从各自替换后的 DIMG 解码。四项保留原始帧头、声明画布、窗口、偏移、像素模式、重复位置和非像素字节。触发的索引 20–22 均延用其原始三个画窗。帧表的重复节奏由原生位置保留，运行时毫秒节拍仍待实机测量。各自独立的 `_m` 路径留待灰度选择确认。 [固定原包帧注册](source-registration.json)

四项各自使用固定原包和已验证装配包的隔离副本，覆盖预检、试装、解包读回、重复安装、恢复及两文件双哈希。装配包使用 `original-result-adventure-isolation-9b7d8251` 读回基线。 [宋江待机](song-wait/verified-overlay/fixture-receipt.json) · [宋江触发](song-trigger/verified-overlay/fixture-receipt.json) · [诸葛亮待机](zhu-wait/verified-overlay/fixture-receipt.json) · [诸葛亮触发](zhu-trigger/verified-overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-characters/player-pilot-v1/classics-song-zhuge-native-idle-trigger-v1/prepare.py'
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-9b7d8251'
foreach ($action in @('song-wait', 'song-trigger', 'zhu-wait', 'zhu-trigger')) {
    python -B $script $action --check --fixture
    python -B $script $action --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
}
```

[逐图生成与实际参考](REFERENCE_IMAGES.md)
