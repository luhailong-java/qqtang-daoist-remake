# 宋江三项原生动作逐图参考

每组逐一打开实际参考图并在独立的内置 ImageGen 调用中按表中顺序提交。三组的首张附件都是 `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/song-jiang/master-rgba.png`，用于保持乌巾、衣饰、正脸身份和卷文书。

| 本次原画 | 其余实际附件按提交顺序及用途 |
| --- | --- |
| [胜利三相](win/master-v1.png) | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/victory-gather.png` 提供正面投影与窄幅收势。 `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/victory-salute.png` 提供笑眼和见礼的双臂动作。 [准确提交](win/submission-v1.json) · [生成记录](win/master-v1.png.generation.json) |
| [退场三相](die/master-v1.png) | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-departure-v1/master-v1.png` 提供离场云魂的正面姿态、玉环和渐长云尾。 `E:/work/qqtang-daoist-remake/assets/effects/states/rescue-upper-cloud-arc/00.png` 提供青玉和细金云弧笔触。 [准确提交](die/submission-v1.json) · [生成记录](die/master-v1.png.generation.json) |
| [落败两相](lose/master-v1.png) | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/master-v1.png` 提供双泪弧的起止、与脸的关系及小尺寸流量的变化。 `E:/work/qqtang-daoist-remake/assets/native-client-ui/emotion-round-v1/painted-cells/013/00.png` 提供圆润青泪与柔和高光。 [准确提交](lose/submission-v1.json) · [生成记录](lose/master-v1.png.generation.json) |

实际成图均在 `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-results-v1/`。胜利目录的 `win/frames/frame-00.png` 至 `frame-02.png` 按三格顺序配准，落败目录的 `lose/frames/frame-00.png` 和 `frame-01.png` 分别来自宽泪弧与窄泪弧。退场 `die/frames/frame-00.png` 至 `frame-08.png` 依次取左格两次、中格三次和右格四次，按原生画窗与透明程度调整。每次缩放都先编码、再从 DIMG 读回。三个 `preview.png` 和退场 `preview.apng` 都由这些导出帧组成。

本批工具未披露实际模型版本或画质参数。 [胜利工具回执](win/result-v1.json) · [退场工具回执](die/result-v1.json) · [落败工具回执](lose/result-v1.json)
