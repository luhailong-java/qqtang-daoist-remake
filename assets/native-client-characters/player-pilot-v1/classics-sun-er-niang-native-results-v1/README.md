# 孙二娘原生胜利与落败动作

Role14 的默认衣层 `11401` 覆盖胜利、败退和落败三条原生路径。胜利从持壶微笑、提壶蓄势过渡到举拳小跳。败退与落败沿用原生的双拍哭泣，长泪流过膝侧，短泪从眼角回落。 [原生预览](preview.png) · [角色和衣层路径](routing-evidence.json)

| 画稿 | 实际参考与用途 |
| --- | --- |
| [透明动作母图](master.png) | [孙二娘原创主图](../../../characters/classics-masters-v1/sun-er-niang/master-rgba.png) 提供金云朱巾、玉绿色衣裳、围襟和云纹茶壶。 [貂蝉结算母图](../classics-diao-xiao-native-results-v1/diao-chan/master.png) 提供道家 Q 版笔触、镜头和结算姿态的幅度。两图按此顺序传入内置图像工具。 [实际输入和生成回执](master.png.generation.json) · [提交提示](prompt.txt) |
| [胜利 0](win/00.png)、[胜利 1](win/01.png)、[胜利 2](win/02.png) | 母图上排三格依次用于持壶、蓄势与小跳。最后一格沿用原生 3 像素腾起高度。 |
| [败退 0](die/00.png)、[败退 1](die/01.png)、[落败 0](lose/00.png)、[落败 1](lose/01.png) | 母图下排前两格表现长泪与短泪。败退和落败路径使用相同的两帧，保留固定源包的字节等同关系。 |

原始画稿按各帧足底等比缩放，三条资源共七个帧位，保留原生偏移、画窗及非像素字节。固定源包和 6,060 项资源的装配快照均通过隔离安装、解包复验、重复安装和字节级恢复。单独的 `_cry` 文件、灰阶伴随版本和实际游戏播放待核。 [固定源包回执](stock-overlay/fixture-receipt.json) · [装配快照回执](patched-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sun-er-niang-native-results-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-sun-er-niang-native-results-v1/prepare.py --check --fixture --base-data $verifiedSnapshotData
```
