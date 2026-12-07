# 貂蝉与小乔原生结算动作

貂蝉挥起团扇庆祝、腾起和低首收扇。小乔展开折扇、腾起后落地，并在落败时垂下折扇。两人各有独立的胜利、退场和结算落败路径，共六条原生资源、23 个帧位。退场和落败保留原生两相重复关系。貂蝉与小乔的腾起帧分别沿用源窗口高出地面 14 和 5 像素的定位。 [原生像素预览](preview.png) · [原生衣层路由](routing-evidence.json)

| 角色 | 原画与生成记录 |
| --- | --- |
| 貂蝉 | [图集](diao-chan/master.png) · [提示词](diao-chan/prompt.txt) · [内置图片工具回执](diao-chan/master.png.generation.json) |
| 小乔 | [图集](xiao-qiao/master.png) · [提示词](xiao-qiao/prompt.txt) · [内置图片工具回执](xiao-qiao/master.png.generation.json) |

每张原画等比采样至原生帧窗。小乔第三帧折扇超出等分网格，按实测轮廓切图后完整保留。固定包和当前装配包的隔离副本均通过装配、重复安装与逐字节回退，实机的触发节拍与画面衔接待验收。 [固定包回执](diao-xiao-result-stock-v1/fixture-receipt.json) · [装配包回执](diao-xiao-result-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-results-v1/prepare.py --check --fixture
```
