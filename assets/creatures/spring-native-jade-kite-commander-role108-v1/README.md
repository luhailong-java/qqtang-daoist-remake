# 木鸢机帅原生站立与行走

机械王国探险 1615 关唯一的 `NPCID=30044`、`ImageID=108` 首领由 `player108.ini` 独占 `cloth18509`。现存站立和行走资源共享一套 120 × 140 四向六相。东、北及南向分别绘制六相，西向沿用固定版六个东西逐相镜像。两条原生路径覆盖 48 个非空帧位，24 个独立画面的偏移、画窗、色彩编码及落脚线均保留。 [关卡绑定与逐帧核验](art-evidence.json) · [原生尺寸总览](native-contact.png)

三片青玉冠、象牙木脸、铜鸟喙、折合云纹木翅与单把空白令牌均延续原画。背向见三片冠与背甲，南向呈现目光和令牌，侧向清楚交替抬起远、近两只爪掌。 [30044 原画](../../maps/exploration/creatures/30044-master-v1.png) · [轮心机君步态参考](../spring-native-wheel-heart-automaton-role106-v1/native-contact.png)

| 生成图 | 游戏内用途 | 实际参考及生成记录 |
| --- | --- | --- |
| [东向母版](e-master.png) | 站稳、远爪抬起及落脚、重心回中。取前四格，对应 00–03。 | [回执](e-master.png.generation.json) · [提示词](e-master.prompt.txt) |
| [东向换脚修正](e-repair.png) | 远爪保持承重，近爪抬升和下降，对应 04–05。 | [回执](e-repair.png.generation.json) · [提示词](e-repair.prompt.txt) |
| [北向母版](n-master.png) | 背甲朝向镜头和双脚后跟交替发力，对应 06–11。 | [回执](n-master.png.generation.json) · [提示词](n-master.prompt.txt) |
| [南向母版](s-master.png) | 面向镜头，令牌、左右爪交替承重，对应 18–23。 | [回执](s-master.png.generation.json) · [提示词](s-master.prompt.txt) |

| 方向 | 六个原生读取位置 |
| --- | --- |
| 东 | [00](frames/00.png) · [01](frames/01.png) · [02](frames/02.png) · [03](frames/03.png) · [04](frames/04.png) · [05](frames/05.png) |
| 北 | [06](frames/06.png) · [07](frames/07.png) · [08](frames/08.png) · [09](frames/09.png) · [10](frames/10.png) · [11](frames/11.png) |
| 西 | [12](frames/12.png) · [13](frames/13.png) · [14](frames/14.png) · [15](frames/15.png) · [16](frames/16.png) · [17](frames/17.png) |
| 南 | [18](frames/18.png) · [19](frames/19.png) · [20](frames/20.png) · [21](frames/21.png) · [22](frames/22.png) · [23](frames/23.png) |

隔离装配、全部帧位原生回读、重复安装和还原均已验证。正式对局的播放节拍与现场观感待复验。 [原生 IMG](jade-kite-commander.img) · [隔离清单](jade-kite-fixture-v1/manifest.json) · [隔离接入回执](jade-kite-fixture-v1/fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-jade-kite-commander-role108-v1/prepare.py --fixture --check
```
