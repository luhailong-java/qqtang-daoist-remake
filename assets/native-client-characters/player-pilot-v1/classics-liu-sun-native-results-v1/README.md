# 刘备与孙二娘原生结算动作

刘备持双剑庆祝、收势和低首；孙二娘提茶壶庆祝、轻跳和低首退场。两位角色各有胜利、对局退场和结算落败三条原生衣层路径，共 18 个非空帧位。刘备胜利第三帧高于足底 7 像素，孙二娘高出 3 像素，均沿用固定原生落点。 [逐帧预览](preview.png) · [原生路径与衣层登记](routing-evidence.json)

| 原画 | 动作和生成记录 |
| --- | --- |
| [刘备](liu-bei/master.png) | [提示词](liu-bei/prompt.txt) · [内置图片工具回执](liu-bei/master.png.generation.json) |
| [孙二娘退场](sun-er-niang/master.png) | [提示词](sun-er-niang/prompt.txt) · [内置图片工具回执](sun-er-niang/master.png.generation.json) |
| [孙二娘胜利修绘](sun-er-niang/victory.png) | [提示词](sun-er-niang/victory-prompt.txt) · [内置图片工具回执](sun-er-niang/victory.png.generation.json) |

胜利修绘让孙二娘在两类动作中以同一只手持茶壶。腾起帧在宽 36 像素的原生窗口内略收横向比例，保留茶壶和手部。两套固定原生退场和落败的帧位及复用顺序分别保留。固定包和装配包的隔离副本均通过安装、逐帧解码、重装及逐字节恢复，指定客户端的六条路径已全部读回。实机播放节拍待验收。 [固定包回执](liu-sun-result-stock-v1/fixture-receipt.json) · [装配包回执](liu-sun-result-overlay-v1/fixture-receipt.json) · [指定客户端装配](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-liu-sun-native-results-v1/prepare.py --check --fixture
```
