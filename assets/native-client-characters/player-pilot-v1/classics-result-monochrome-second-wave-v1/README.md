# 六位角色的原生灰阶胜负动作

唐僧、武松、孙尚香、刘备和孙二娘的胜利、退场和失败，以及诸葛亮的胜利和失败，共 17 条原生衣装路径、82 个帧位。以原生 `0x80` 灰阶分支寻址，使用指定客户端已读回的原创彩色衣装作为逐帧画稿。原生灰阶帧窗较窄时全身与手持道具等比缩放，位移按带符号偏移对齐。82 帧解码后的 A32 可见像素均连为一块。 [原生像素预览](native-contact.png) · [角色配置、彩色画稿和逐帧验证](art-evidence.json)

| 角色 | 灰阶衣装资源号 | 动作帧位 | 原生坐标逐帧预览 |
| --- | --- | --- | --- |
| 唐僧 | 10601 | 3 / 4 / 4 | [唐僧](06/native-contact.png) |
| 武松 | 10701 | 9 / 4 / 4 | [武松](07/native-contact.png) |
| 孙尚香 | 10801 | 14 / 4 / 4 | [孙尚香](08/native-contact.png) |
| 刘备 | 11301 | 3 / 4 / 4 | [刘备](13/native-contact.png) |
| 孙二娘 | 11401 | 3 / 2 / 2 | [孙二娘](14/native-contact.png) |
| 诸葛亮 | 12001 | 胜利 12，失败 2 | [诸葛亮](20/native-contact.png) |

沿用灰阶帧的原生位置和重复关系。武松、孙尚香的庆胜灰阶动画与正常彩色动画具有不同的复帧关系，按实际灰阶位置输出。读取孙尚香同时存在的固定 INI 和有效 CFG，确认两份动作门值一致。诸葛亮退场没有同版 `cloth12001_die_m.img`，本批覆盖可核验的两条灰阶路径。实际状态触发、角色叠放和动作速度待原生实机验收。

固定原始封包及实装封包副本均通过隔离安装、逐帧读回、重复安装和字节级恢复。指定客户端已读回 17 条路径。 [固定包回执](stock-overlay-v1/fixture-receipt.json) · [活跃包副本回执](gray-second-wave-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-result-monochrome-second-wave-v1/prepare.py --check
```

便携复验使用两批灰阶脚本、原生图像格式读取器、此目录及 `art-evidence.json` 记录的原创彩色图和清单。具备固定归档和相同包副本时，可追加 `--verify-source --fixture --base-data <副本目录>` 验证重建和事务。
