# 关羽淘汰下沉过渡逐图参考

每个方向先打开两张对应参考，并将以下路径按表格顺序实际传给该方向的独立生成。完整调用和回执在各节链接中。

## 朝右 · `transition-e.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/e.png` | 右侧面朝向、青龙刀在画面左边、头顶高度和支撑靴起始位置 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/eliminated-e.png` | 朝右单膝收势、原握刀侧、刀尾落点和终段水平线 |

原稿和导出切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/e-master-v1.png`。[提示词](e-prompt-v1.txt) · [实际提交](e-submission-v1.json) · [工具回执](e-result-v1.json) · [生成记录](e-master-v1.png.generation.json)

## 背面 · `transition-n.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/n.png` | 后脑巾结、后背甲与横腰带，刀在画面右边 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/eliminated-n.png` | 背面落膝和右手持刀位置，校对屈膝时的靴面和后袍 |

原稿和导出切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/n-master-v2.png`。[提示词](n-prompt-v2.txt) · [实际提交](n-submission-v2.json) · [工具回执](n-result-v2.json) · [生成记录](n-master-v2.png.generation.json)

## 朝左 · `transition-w.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/w.png` | 左侧面、刀在画面右边，确认武器及前后脚画面关系 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/eliminated-w.png` | 朝左单膝收势、左前靴与刀杆支点 |

原稿和导出切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/w-master-v1.png`。[提示词](w-prompt-v1.txt) · [实际提交](w-submission-v1.json) · [工具回执](w-result-v1.json) · [生成记录](w-master-v1.png.generation.json)

## 正面 · `transition-s.png`

| 实际输入图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/s.png` | 正向双肩、画面左侧握刀手、额饰和玉葫芦 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-eliminated-v1/eliminated-s.png` | 面部最终下沉、可见支撑膝、靴底和服饰褶皱 |

原稿和导出切片来源 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/s-master-v1.png`。[提示词](s-prompt-v1.txt) · [实际提交](s-submission-v1.json) · [工具回执](s-result-v1.json) · [生成记录](s-master-v1.png.generation.json)

北向首次调用在应用刷新时中断，留下 `n-prompt-v1.txt` 和 `n-submission-v1.json`。有可核实工具原稿和回执的是上表采用的第二次调用。

`E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/transition-atlas.png` 与 `E:/work/qqtang-daoist-remake/assets/characters/classics-guan-yu-elimination-motion-v1/three-phase-preview.png` 分别用本目录内的四张 `transition-{e,n,w,s}.png` 拼接；三相预览另使用上表内八张首尾图。四条 `{e,n,w,s}-three-phase.gif` 逐向使用同样的源文件。没有将预览拼图前置给生成调用。
