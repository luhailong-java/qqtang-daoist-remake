# 唐僧原生胜利、退场和落败

Role6 绑定 `cloth10601_win.img`、`cloth10601_die.img`、`cloth10601_lose.img`。三条资源共有 11 个原生帧位。胜利为三张独立的举手、垂眼和招手，退场与落败使用同版原生共同登记的两拍哭泣表演，按 `0,1,0,1` 重复。 [角色登记与路由](routing-evidence.json) · [原生尺寸预览](preview.png)

| 原画 | 装入用途 |
| --- | --- |
| [胜利三格原画](win-master.png) | 沿用唐僧的玉冠、袈裟和左手朱册。三个原生位置表现抬手见礼、含笑伏身及招手收势。 [实际提交和参考](win-master.png.generation.json) |
| [双相落败原画](loss-master.png) | 抬颌细泪与俯身宽泪分别进入两个源画窗。沿用同版两条动作相同的落败表演。 [实际提交和参考](loss-master.png.generation.json) |

绘制采用项目唐僧原创主图，胜利和落败分别传入同项目的诸葛亮胜利姿势及原创哭泣母图作为风格参考。绘制色彩、尺寸、路径和确切参考可从回执追溯。保持帧画窗、偏移、接地和复帧，去除落败母图低透明边雾。固定源包隔离环境通过试装、读回、重装和还原。客户端触发、实速和画面待验。 [装配清单](stock-overlay/manifest.json) · [隔离回执](stock-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-tang-seng-native-results-v1/prepare.py --check --fixture
```
