# 春节暂停双态画稿参考

内置图像工具使用下表三张图生成 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/master-v1.png`。生成前逐张打开了对应参考。双格母图的左格为房主的暂停牌，右格为访客的沙漏等待牌。 [实际附件与提示词](submission-v1.json) · [母图生成记录](master-v1.png.generation.json)

| 实际传入的参考图绝对路径 | 房主暂停牌 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/resume.png` | 访客等待牌 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/wait.png` |
| --- | --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v5/dialog/panel.png` | 对照纸绢弹窗上的暖铜边、朱绳和留白。 | 对照同一纸绢弹窗上的暖铜边、朱绳和留白。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` | 确定深玉面、暖金双线和金色双竖条的明暗。 | 确定深玉面、暖金双线和金色沙漏的明暗。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/results/draw.png` | 参考凸圆玉珠、铜云纹、材质厚度和柔和边缘。 | 参考凸圆玉珠、铜云纹、材质厚度和柔和边缘。 |

两张运行图的直接裁切输入均为双格母图，房主用左格，访客用右格。输出各为 256×256 RGBA。两格使用相同裁切和居中尺寸，抹去 Alpha 小于 8 的零星像素。生成要求的格内留边为 14%，母图最小可见边距为 60 像素，低于目标，两块牌与朱绳均完整。 [裁切和哈希清单](manifest.json)

尺寸样张 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/scale-preview.png` 实际由 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/resume.png`、`E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/wait.png` 和 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v5/dialog/panel.png` 合成，供核对两张牌在弹窗底板上的 88 及 52 像素缩放效果。用户画风验收待回执。
