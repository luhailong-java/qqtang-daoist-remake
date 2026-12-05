# 赵云对局淘汰过渡逐图参考

生图前逐张打开下列八张角色端帧。东北一组、西南一组，各将本组的四张原 PNG 直接传入图像工具，未制作参考拼图。

| 编号 | 实际输入绝对路径 | 用途 |
| --- | --- | --- |
| E1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/e.png` | 东向起势，朝屏幕右的脸、站姿与画面左侧的枪。 |
| E3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-e.png` | 东向收势，单膝落地、前脚与手握枪杆。 |
| N1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/n.png` | 北向起势，后盔、披风和画面右侧的枪。 |
| N3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-n.png` | 北向收势，背面对齐、后靴与膝部关系。 |
| W1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/w.png` | 西向起势，面朝屏幕左、红缨在面部左侧。 |
| W3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-w.png` | 西向收势，前靴近枪尾，后膝落地，披风顺势下垂。 |
| S1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/s.png` | 南向起势，正面发盔、股甲、原右手持枪。 |
| S3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-eliminated-v1/eliminated-s.png` | 南向收势，缨枪支点、前脚与空手扶腿。 |
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/master-v1.png` | 东北透明母图，左东右北。 |
| B | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/master-ws-v1.png` | 西南透明母图，左西右南。 |
| E2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/eliminate-mid-e.png` | 新东向剪出帧。 |
| N2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/eliminate-mid-n.png` | 新北向剪出帧。 |
| W2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/eliminate-mid-w.png` | 新西向剪出帧。 |
| S2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-elimination-motion-v1/eliminate-mid-s.png` | 新南向剪出帧。 |

| 输出 | 实际输入与作用 |
| --- | --- |
| [东北母图](master-v1.png) | 按 E1、E3、N1、N3 输入。左格在东向站立和单膝之间过渡，右格在北向站立和单膝之间过渡。 |
| [西南母图](master-ws-v1.png) | 按 W1、W3、S1、S3 输入。左格在西向站立和单膝之间过渡，右格在南向站立和单膝之间过渡。 |
| [东向单帧](eliminate-mid-e.png) | 生成实传 E1、E3、N1、N3，主要沿 E1、E3 的身形。切出 A 左格。 |
| [北向单帧](eliminate-mid-n.png) | 生成实传 E1、E3、N1、N3，主要沿 N1、N3 的背面身形和持枪侧。切出 A 右格。 |
| [西向单帧](eliminate-mid-w.png) | 生成实传 W1、W3、S1、S3，主要沿 W1、W3 的枪与重心。切出 B 左格。 |
| [南向单帧](eliminate-mid-s.png) | 生成实传 W1、W3、S1、S3，主要沿 S1、S3 的正面站姿和手部。切出 B 右格。 |
| [东向 APNG](eliminate-e-preview.apng) | E1 → E2 → E3，逐帧原尺寸。 |
| [北向 APNG](eliminate-n-preview.apng) | N1 → N2 → N3，逐帧原尺寸。 |
| [西向 APNG](eliminate-w-preview.apng) | W1 → W2 → W3，逐帧原尺寸。 |
| [南向 APNG](eliminate-s-preview.apng) | S1 → S2 → S3，逐帧原尺寸。 |
| [四格图集](elimination-mid-2x2.png) | E2、N2、W2 和 S2 原像素拼接。 |
| [三相对照](three-phase-contact.png) | 东、北、西、南分别按上表三帧顺序排列，标出地面线。 |
| [握点与支点](support-points.png) | E2、N2、W2、S2 上标记实际握枪、枪尾、前脚、后趾位置。 |

两个归档原图与各自 C 盘原件同字节。

- A 为 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-1f1ddfd5-728b-4441-abd2-2653051713f6.png`。SHA-256 为 `cd9176fbc14ce7c404af90bcf0b855cb0b21baa2ef7f20d4816e4bed67a21d9e`。[提示词](prompt-v1.txt) · [提交](submission-v1.json) · [工具回执](result-v1.json) · [生成记录](master-v1.png.generation.json)
- B 为 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-acfa8d71-39ed-48ee-b606-41b834e5c2f4.png`。SHA-256 为 `094f0c1801a037924f2c05a1cec48c701859aff6f0f376e742484fbdc83d5625`。[提示词](prompt-ws-v1.txt) · [提交](submission-ws-v1.json) · [工具回执](result-ws-v1.json) · [生成记录](master-ws-v1.png.generation.json)
