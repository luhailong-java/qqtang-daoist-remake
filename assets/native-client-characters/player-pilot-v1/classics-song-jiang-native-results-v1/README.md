# 宋江原生胜利、退场和落败

宋江占用原生 Role9。固定包 109 份编号 INI 和 2 份 CFG 的静态解析显示，三条普通动作均由该角色独占。原生衣层由站姿编号 `10901` 与动作后缀定位，配置启用值为 `10904` 或 `10905`。画稿沿用乌巾、金云扣、墨玉袍、红束带和卷文书。

| 普通动作 | 画面与原生注册 |
| --- | --- |
| 胜利 `cloth10901_win.img` | [微笑](win/frames/frame-00.png)、[屈膝](win/frames/frame-01.png)、[握卷腾起](win/frames/frame-02.png)。保留三处 36 像素宽的原窗，脚底依次为 y81、y81、y78。 [原生预览](win/preview.png) · [路由](win/routing-evidence.json) |
| 退场 `cloth10901_die.img` | 三张云魂原画进入九个原生位置，画窗起点从 y78 上升至 y38，逐帧退淡。第 9 位原生空记录逐字节保留。 [原生预览](die/preview.png) · [单次回放](die/preview.apng) · [路由](die/routing-evidence.json) |
| 落败 `cloth10901_lose.img` | [宽泪弧哭势](lose/frames/frame-00.png)、[收束哭势](lose/frames/frame-01.png)，卷文书留在手中，两侧青泪和落点从 DIMG 解码后仍可辨读。两处脚底都在 y80。 [原生预览](lose/preview.png) · [路由](lose/routing-evidence.json) |

普通衣层 PNG 全部从输出 DIMG 解码。原帧头、声明画布、窗口、带符号偏移、像素格式和非像素字节均保留。固定包同时保留三条独立 `_m` 路径，静态证据待核的还有同源 `_cry` 条目的独立调用条件。

三项在固定原包及已验证装配包的隔离副本分别完成试装、解码读回、重复安装和完全恢复。实机触发、正式节拍和用户目验待核。 [胜利装配回执](win/verified-overlay/fixture-receipt.json) · [退场装配回执](die/verified-overlay/fixture-receipt.json) · [落败装配回执](lose/verified-overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-results-v1/prepare.py'
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-d0d482d8'
foreach ($action in @('win', 'die', 'lose')) {
    python -B $script $action --check --fixture
    python -B $script $action --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
}
```

[逐图生成与实际参考](REFERENCE_IMAGES.md)
