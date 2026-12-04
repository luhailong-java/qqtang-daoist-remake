# 团子灯灵受击逐图参考

`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/master-v1.png` 为本次内置图像工具的原始母图。生成前实际打开并传入两张项目参考。

- `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-v1/normal.png` 用于原站姿、正面偏右的视角、身体比例和地面位置。
- `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-animation-v1/walk-01.png` 用于统一运动中的冠珠、朱砂灯壳、姿势尺度和小尺寸描边。

生成实参和附件顺序见 [提交](submission-v1.json) · [提示词](prompt-v1.txt) · [返回](result-v1.json) · [图像字节记录](master-v1.png.generation.json)。

| 成图 | 实际像素来源和用途 |
| --- | --- |
| `hit-01.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/master-v1.png` 左上，受击轻压。 |
| `hit-02.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/master-v1.png` 右上，短暂弹回。 |
| `hit-03.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/master-v1.png` 左下，站稳身体。 |
| `hit-04.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/master-v1.png` 右下，恢复原表情。 |
| `hit-atlas.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-04.png` 按行原像素拼格。 |
| `hit-contact.png` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-04.png` 在浅深两底色上比较脚底位置与表情。 |
| `hit-preview.apng` | `E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-01.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-02.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-03.png`、`E:/work/qqtang-daoist-remake/assets/creatures/spring-festival-normal-hit-v1/hit-04.png` 用于单次逐帧播放。 |

裁切去除低于 Alpha 4 的残留边缘像素，四个单帧共同使用等比缩放。输出像素框和源图坐标记录在 [清单](manifest.json)。
