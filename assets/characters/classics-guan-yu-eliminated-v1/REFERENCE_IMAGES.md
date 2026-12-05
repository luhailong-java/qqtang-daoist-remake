# 关羽对局淘汰四向逐图参考

下列立姿与受击图均在出图前逐张打开，并按列出的顺序实际通过 `referenced_image_paths` 传入对应原稿生成。四帧分别独立生成，逐张照同向战斗资源校对身份、镜头朝向和握刀侧。

## 朝右 · `eliminated-e.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/e.png` | 右侧面镜头、屏幕左侧的握刀手及玉绿衣饰 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/guan-yu/hurt-e.png` | 右侧既有受击轮廓、握刀位置和动作幅度参照 |

原稿与切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/e-master-v1.png`。[提示词](e-prompt-v1.txt) · [实际提交](e-submission-v1.json) · [工具回执](e-result-v1.json) · [生成记录](e-master-v1.png.generation.json)

## 朝背 · `eliminated-n.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/n.png` | 背向镜头、后脑帽结和画面右侧青龙偃月刀 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/guan-yu/hurt-n.png` | 背面受击时肩颈、背面褶痕和刀杆间距 |

原稿与切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/n-master-v1.png`。[提示词](n-prompt-v1.txt) · [实际提交](n-submission-v1.json) · [工具回执](n-result-v1.json) · [生成记录](n-master-v1.png.generation.json)

## 朝左 · `eliminated-w.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/w.png` | 左侧面镜头、屏幕右侧的握刀手及帽袍层次 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/guan-yu/hurt-w.png` | 左侧既有受击轮廓、原握刀方向和动作幅度参照 |

原稿与切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/w-master-v1.png`。[提示词](w-prompt-v1.txt) · [实际提交](w-submission-v1.json) · [工具回执](w-result-v1.json) · [生成记录](w-master-v1.png.generation.json)

## 正面 · `eliminated-s.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/s.png` | 正向镜头、画面左侧青龙偃月刀及额饰、玉葫芦 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-hurt-directions-v1/guan-yu/hurt-s.png` | 正面受击辨识、闭眼表情和衣袖色块 |

原稿与切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/s-master-v1.png`。[提示词](s-prompt-v1.txt) · [实际提交](s-submission-v1.json) · [工具回执](s-result-v1.json) · [生成记录](s-master-v1.png.generation.json)

## 图集与方向对照

派生图集 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/eliminated-atlas.png` 以 E、N、W、S 阅读顺序拼接本目录下的 `eliminated-e.png`、`eliminated-n.png`、`eliminated-w.png`、`eliminated-s.png`。

方向预览 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/directions-preview.png` 按同一顺序显示本批四张淘汰单帧，并排放置各方向相应的既有站姿与受击图。既有资源的绝对路径见上表。生成调用只直接传入各自的对应两张原参考。
