# 孙悟空四向跑姿的实际参考

成图为 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-run-v1/sun-wukong/master-v1.png`。出图前已打开以下两张图，两张均实际传给此次内置图像工具。 [实际请求](submission-v1.json) · [母图回传](result-v1.json) · [生成记录](master-v1.png.generation.json)

| 实际参考绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` | 已采用的孙悟空四向母图。按左上向右、右上正背、左下向左、右下正面的顺序固定朝向，并参考四格的头身比例、武器、服装和猴尾。主体分别来自该母版四个同向格。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/sun-wukong/master-rgba.png` | 项目已采用的单人母版。固定猴脸、金箍、红巾、虎裙、绿腰带、金箍棒和黑金靴。 |

四格导出的直接来源均为此次生成的 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-run-v1/sun-wukong/master-v1.png`，按下表对应象限取图。上表两张参考所提供的细节由四格共同继承。

| 方向 | 来源位置与识别特征 |
| --- | --- |
| E 向右 | 左上，侧脸朝右，后侧靴下伸，前腿抬起。 |
| N 向后 | 右上，正背、后脑可见，抬起的一只靴底可见。 |
| W 向左 | 左下，侧脸朝左，后侧靴下伸，前腿抬起。 |
| S 正面 | 右下，两眼可见，一膝抬起，另一只靴向下。 |

原母图为 1254×1254 RGBA，四格真透明，均保留一条完整猴尾和两端完整的金箍棒。Alpha≥8 的最小格边距为 34 像素，小于生成请求中的 10% 余量，各格轮廓仍在格内。[方向、鞋底与容差检查](semantic-readback.json)

本批每个方向只生成一个跑姿。正式游戏的连续跑步周期、原生资源注册和视觉验收仍待完成。
