# 团子灯灵步行逐图参考

## 母图

`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/master-v1.png` 是本次内置图像工具返回的 1254 × 1254 RGBA 原图，原字节直接保留。生成前实际打开并传入两张图。

- `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal.png` 提供已经入场的站姿、角色视角、外轮廓和脚底比例。它也作为离线预览中的站姿对照。
- `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal/master-v1.png` 提供角色原始画法，保留朱砂灯绢、团子米色身、冠顶玉珠和云纹金边。

实际输入顺序、提交内容和返回回执见 [输入](submission-v1.json) · [提示词](prompt-v1.txt) · [返回](result-v1.json) · [母图记录](master-v1.png.generation.json)。

## 单帧与组图

| 成图 | 实际像素来源及用法 |
| --- | --- |
| `walk-01.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/master-v1.png` 左上，左脚落地。 |
| `walk-02.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/master-v1.png` 右上，右脚提起经过。 |
| `walk-03.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/master-v1.png` 左下，右脚落地。 |
| `walk-04.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/master-v1.png` 右下，左脚提起经过。 |
| `walk-atlas.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-04.png` 原像素按行拼格。 |
| `walk-contact.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal.png` 用作左侧站姿，另四列采用 `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-04.png`，共同脚底线用于比较两种显示尺寸。 |
| `walk-preview.apng` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-04.png` 等比缩小后依序播放。 |

四个单帧共用等比缩放，导出时剔除 Alpha 低于 4 的残留边缘像素。裁切框和各帧最终像素框见 [清单](manifest.json)。
