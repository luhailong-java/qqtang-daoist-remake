# 刘备两张原画逐图实际参考

两张透明母图用独立的内置 ImageGen 调用绘制。每次先传 `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/liu-bei/master-rgba.png`，固定刘备的玉冠、下垂短须、金边玉绢和双剑。以下另两张图按实际顺序查看并传入。

| 成图 | 实际附件与用途 |
| --- | --- |
| [胜利三相](win/master-v1.png) | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-results-v1/win/master-v1.png` 提供同项目的三相正向窄轮廓和预备至腾起的幅度。 `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-result-motion-v1/victory-salute.png` 提供正向笑姿和淡暖材质层次。 [准确提交](win/submission-v1.json) · [工具结果](win/result-v1.json) · [生成记录](win/master-v1.png.generation.json) |
| [落败双相](lose/master-v1.png) | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-results-v1/lose/master-v1.png` 提供双泪弧与角色叠层、地面前两道溅滴的表现。 `E:/work/qqtang-daoist-remake/assets/native-client-ui/emotion-round-v1/painted-cells/013/00.png` 提供青泪色相、柔和高光和圆润边缘。 [准确提交](lose/submission-v1.json) · [工具结果](lose/result-v1.json) · [生成记录](lose/master-v1.png.generation.json) |

母图和原生导出均在 `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-liu-bei-native-results-v1/`。 `win/frames/frame-00.png` 至 `frame-02.png` 分别取胜利左、中、右格。 `lose/frames/frame-00.png` 至 `frame-03.png` 由左侧细泪弧和右侧粗泪弧交替导出，同一组帧用于 `die` 和 `lose` 原生路径。两个 `preview.png` 均由最终 DIMG 的回读帧组成。

本次工具未披露两次调用的实际模型版本与画质。
