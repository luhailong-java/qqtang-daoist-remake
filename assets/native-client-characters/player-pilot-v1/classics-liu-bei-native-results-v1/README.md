# 刘备原生胜利、退场和落败

刘备使用原生 Role13。固定包 109 份编号 INI 和 2 份 CFG 的静态解析显示，三条普通动作衣层都由该角色独占。衣层以站立编号 `11301` 加动作后缀读取，配置启用值为 `11304` 或 `11305`。 [路由取证](routing-evidence.json)

| 动作 | 原生帧位与画面 |
| --- | --- |
| `cloth11301_win.img` | [微笑](win/frames/frame-00.png)、[屈膝](win/frames/frame-01.png)、[握剑腾起](win/frames/frame-02.png)。三个窗口均宽 36 像素，脚底 y81、y81、y74。 [原生尺寸两倍对照](win/preview.png) |
| `cloth11301_die.img`、`cloth11301_lose.img` | 固定源两档逐字节相同。重绘两张正面青泪姿态后，仍以 `0,1,0,1` 排列，两个输出容器也逐字节相同。脚底统一为 y81。 [细泪弧](lose/frames/frame-00.png) · [粗泪弧](lose/frames/frame-01.png) · [四位对照](lose/preview.png) |

造型沿用刘备的玉冠、下垂短须、金边玉绢袍、朱砂腰带及两柄剑。哭泣两相把剑收在身体前侧，左右泪弧留有间隔。两个原生泪弧窗口居中保留适量透明边，让武器和五官保持原画比例。PNG 从最终 DIMG 解码，保留其帧位、声明尺寸、偏移、像素模式、非像素字节与确切重复关系。固定资源中独立 `_cry` 的触发条件和三条 `_m` 的选择仍待实机证据。

固定原包与已验证装配包的隔离复制件均完成试装、逐项解码读回、重复安装和完整恢复。实机触发、正式时序及用户目验待验。 [胜利装配回执](win/verified-overlay/fixture-receipt.json) · [两条哭泣动作装配回执](lose/verified-overlay/fixture-receipt.json)

```powershell
$script = 'assets/native-client-characters/player-pilot-v1/classics-liu-bei-native-results-v1/prepare.py'
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-d0d482d8'
foreach ($group in @('win', 'lose')) {
    python -B $script $group --check --fixture
    python -B $script $group --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
}
```

[逐图实际参考和工具回执](REFERENCE_IMAGES.md)
