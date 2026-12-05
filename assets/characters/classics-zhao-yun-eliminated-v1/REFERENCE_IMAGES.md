# 赵云四向淘汰逐图参考

绘制前逐张打开 E、N、W、S，按表中顺序直接传入图像工具。一次调用绘制四格透明母图，使用下列现有赵云战斗站姿的原 PNG。

| 编号 | 实际参考或直接输入的绝对路径 | 用途 |
| --- | --- | --- |
| E | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/e.png` | 向屏幕右的盔甲、脸、右手红缨枪的画面侧与轮廓。 |
| N | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/n.png` | 后脑盔、披风纹饰和画面右侧的枪。 |
| W | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/w.png` | 向屏幕左的脸和甲片，画面左侧枪、后方青金披风。 |
| S | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/s.png` | 正脸、红色腰结、白羽盔、银铠和画面左侧枪。 |
| M | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/master-v1.png` | 原样存档的四格透明生成母图，离线裁切输入。 |
| CE | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-e.png` | 东向单膝收势成图，供图集和站姿对照。 |
| CN | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-n.png` | 北向单膝收势成图，供图集和站姿对照。 |
| CW | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-w.png` | 西向单膝收势成图，供图集和站姿对照。 |
| CS | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-s.png` | 南向单膝收势成图，供图集和站姿对照。 |

| 成图 | 实际输入与用途 |
| --- | --- |
| [master-v1.png](master-v1.png) | 工具直接输入 E、N、W、S。分别匹配四格方向、同一角色的披风和持枪侧。 |
| [eliminated-e.png](eliminated-e.png) | E、N、W、S 随母图直接输入，E 约束朝右的持枪和面部轮廓。从 M 左上格切出。 |
| [eliminated-n.png](eliminated-n.png) | E、N、W、S 随母图直接输入，N 约束背向、披风和画面右侧枪。从 M 右上格切出。 |
| [eliminated-w.png](eliminated-w.png) | E、N、W、S 随母图直接输入，W 约束朝左轮廓和前方红缨。从 M 左下格切出。 |
| [eliminated-s.png](eliminated-s.png) | E、N、W、S 随母图直接输入，S 约束正面银铠和腰结。从 M 右下格切出。 |
| [eliminated-2x2.png](eliminated-2x2.png) | CE、CN、CW、CS 原像素拼成行优先四格。 |
| [standing-and-eliminated.png](standing-and-eliminated.png) | E 与 CE、N 与 CN、W 与 CW、S 与 CS 依次配对，核对朝向、脚底和 64 像素轮廓。 |

工具原图保存在 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-e4fbdf6c-3d7f-4b65-aac2-f9fb37e98744.png`。归档母图同字节，SHA-256 为 `3991378499b7790bc2a673bf65603aede7243d13d703d4b68e6a253b9e3dd475`。[原始提示词](prompt-v1.txt) · [实际提交](submission-v1.json) · [工具回执](result-v1.json) · [生成记录](master-v1.png.generation.json)
