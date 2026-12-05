# 天降糖泡落点逐图参考

绘制前逐张打开 B、R、F，按顺序将这三个原 PNG 直接输入图像工具。一张 2 × 2 透明母图同时绘制四相，未创建参考拼图。

| 编号 | 实际参考图或离线直接输入的绝对路径 | 用途 |
| --- | --- | --- |
| B | `E:/work/qqtang-daoist-remake/assets/effects/bubbles/bomb-1/00.png` | 现有糖泡的青玉、金边、祥云反光，作为叠片合成预览的固定泡体。 |
| R | `E:/work/qqtang-daoist-remake/assets/effects/spring-festival-player-events-v1/respawn.png` | 现有春节青玉云脚和金边纹饰。 |
| F | `E:/work/qqtang-daoist-remake/assets/effects/spring-bubble-break-v1/04-fade.png` | 碎泡尾迹的冷青半透明材质和消散方向。 |
| M | `E:/work/qqtang-daoist-remake/assets/effects/spring-sky-bubble-landing-v1/master-v1.png` | 图像工具原样归档的透明母图，离线裁切四格。 |
| E1 | `E:/work/qqtang-daoist-remake/assets/effects/spring-sky-bubble-landing-v1/01-cue.png` | 落点提示的导出图，供图集及预览。 |
| E2 | `E:/work/qqtang-daoist-remake/assets/effects/spring-sky-bubble-landing-v1/02-descend.png` | 下降尾迹的导出图，供图集及预览。 |
| E3 | `E:/work/qqtang-daoist-remake/assets/effects/spring-sky-bubble-landing-v1/03-contact.png` | 触地云纹的导出图，供图集及预览。 |
| E4 | `E:/work/qqtang-daoist-remake/assets/effects/spring-sky-bubble-landing-v1/04-ripple.png` | 涟漪消散的导出图，供图集及预览。 |

| 产物 | 实际输入及用途 |
| --- | --- |
| [master-v1.png](master-v1.png) | B、R、F 均直接进图像工具。B 给出当前糖泡配色，R 给出春节金边云纹，F 给出半透明尾迹。 |
| [01-cue.png](01-cue.png) | B、R、F 随母图直接提交，主用 B 和 R 确定提示环配色和侧卷，从 M 左上格切出。 |
| [02-descend.png](02-descend.png) | B、R、F 随母图直接提交，主用 B 和 F 确定空心下降尾迹，从 M 右上格切出。 |
| [03-contact.png](03-contact.png) | B、R、F 随母图直接提交，主用 R 的青金云纹及 B 的暖金泡边，从 M 左下格切出。 |
| [04-ripple.png](04-ripple.png) | B、R、F 随母图直接提交，主用 F 的清透短尾迹，从 M 右下格切出并统一调低透明度。 |
| [landing-atlas.png](landing-atlas.png) | E1、E2、E3、E4 原像素横排拼接。 |
| [scale-preview.png](scale-preview.png) | E1、E2、E3、E4 独立排列，再与 B 叠放核验 64／32 像素格子。 |
| [landing-preview.apng](landing-preview.apng) | E1、E2、E3、E4 原像素按时序播放一次。 |

原始归档与 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-506cda21-eacf-438b-b6df-d9a77b2c5e0c.png` 同字节，SHA-256 为 `1e96e6a6f2956796a8961c8cfe5c035043d2eec0d34e9ae4b6036f8a167e868b`。[原始提示词](prompt-v1.txt) · [实际提交](submission-v1.json) · [工具回执](result-v1.json) · [生成证据](master-v1.png.generation.json)
