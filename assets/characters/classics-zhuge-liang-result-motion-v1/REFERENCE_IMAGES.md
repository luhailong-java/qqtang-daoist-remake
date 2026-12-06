# 诸葛亮正面胜负动作实际参考

一次宿主内置图像调用同时实传三张图片。回执未提供实际模型或质量，这次未使用 API Key。

| 编号 | 实传参考绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/s.png` | 已有游戏正面站姿，角色比例、正面镜头和地面基准 |
| B | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhuge-liang/diagnostic-128.png` | 原创角色脸型、帽冠、衣袍和同侧白羽扇 |
| C | `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-result-transitions-v1/three-phase-preview.png` | 已有角色结算三相的动作幅度及相位间隔参考 |

| 成图 | 实传参考用途 |
| --- | --- |
| [胜负母图](master-v1.png) | A、B、C 锁定造型、正面镜头和两套三相动作。 [实际提示](prompt-v1.txt) · [生成回执](master-v1.png.generation.json) |
| [胜利收扇](victory-gather.png) | A 定站稳比例，B 定羽扇，C 定胜利起拍。母图左上 |
| [胜利见礼](victory-salute.png) | A 定脚底，B 定扇子与发冠，C 定胜利高点。母图上中 |
| [胜利站定](victory-settle.png) | A 定回到正面体量，B 定人物识别，C 定胜利收势。母图右上 |
| [落败低扇](defeat-lower.png) | A 定常规站姿，B 定羽扇，C 定情绪转弱的起拍。母图左下 |
| [落败行礼](defeat-bow.png) | A 定双靴落点，B 定俯视可见的帽冠与绢袍，C 定落败中段。母图下中 |
| [落败收势](defeat-settle.png) | A 定站位，B 定剪影和法器，C 定末势与停留构图。母图右下 |

图集和单次回放直接使用上述六张切片。静态对照左列另读 A。
