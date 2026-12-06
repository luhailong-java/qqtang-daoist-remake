# 诸葛亮困泡与获救实际参考

均使用宿主内置图像工具，调用未使用 API Key，回执未披露实际模型或画质。两个生成步骤分别保留原图、实际参数、完整提示和返回记录。

| 编号 | 实传参考绝对路径 | 用途 |
|---|---|---|
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-stand-directions-v1/s.png` | 诸葛亮正面站姿、镜头和出泡后接势 |
| B | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhuge-liang/diagnostic-128.png` | 帽冠、五官、朱腰带及白羽扇身份 |
| C | `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-bubble-capture-v1/capture-atlas.png` | 本游戏现有入泡、泡壁环纹与两侧挣动节奏 |
| D | `C:/Users/luyua/.codex/generated_images/01a24990-8617-7152-a50f-c02e87f0a2ca/exec-a2ed2dcd-9e5d-4e81-a309-2d3a9189f6cc.png` | 第二次调用的实图，继续使用诸葛亮同一泡壁玉色、金云纹、红绳和扇子轮廓。 [仓内同字节母图](capture-master-v1.png) |
| E | `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-bubble-escape-v1/escape-4x1.png` | 同游戏已有开裂、断开、落地和回正的帧序 |

| 成图 | 实传图与用途 |
|---|---|
| [入泡母图](capture-master-v1.png) | A、B、C，同一角色相位、泡壁和镜头。 [完整提示](capture-prompt-v1.txt) · [回执](capture-master-v1.png.generation.json) |
| [升起](enclose.png) | A、B 固定身份和站向，C 提供半开泡壁。左上格 |
| [闭合](sealed.png) | A、B 固定角色，C 提供闭合玻璃玉泡。右上格 |
| [向左挣动](lean-left.png) | A、B 固定角色与法器，C 提供完整泡壁与重心偏左。左下格 |
| [向右挣动](lean-right.png) | A、B 固定角色与法器，C 提供完整泡壁与重心偏右。右下格 |
| [出泡母图](escape-master-v1.png) | D、A、E，衔接同一困泡动作、正面接势和获救顺序。 [完整提示](escape-prompt-v1.txt) · [回执](escape-master-v1.png.generation.json) |
| [开裂](crack.png) | D 保持闭合泡外形，A 保持身份，E 提供顶部裂纹的第一时相。左上格 |
| [裂开](open.png) | D 保持玉泡材质，A 固定扇子和镜头，E 提供分离的左右半弧。右上格 |
| [落地](land.png) | D 延续形象，A 提供角色比例和脚底，E 参考屈膝落地。左下格 |
| [回正](recovery.png) | D 延续脸和法器，A 提供接回正面站姿，E 参考双脚落稳。右下格 |

每个回放、图集及底色对照都引用上述原尺寸切片。站姿对照额外直接读取 A。
