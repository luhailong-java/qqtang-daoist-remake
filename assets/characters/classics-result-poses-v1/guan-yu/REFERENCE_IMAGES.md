# 关羽胜负结算姿态参考

本批使用宿主内置 `image_gen.imagegen`。同一张透明四格原稿绘制全部姿态，采用现有关羽的服饰、青龙偃月刀和近正面战斗视角。未收到模型或质量档位字段。原始提交实参、返回字段和源图校验记录见本目录的 `submission-v1.json`、`result-v1.json` 和 `master-v1.png.generation.json`。

| 成图 | 实际图像输入和用途 |
| --- | --- |
| `master-v1.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/guan-yu/master-rgba.png` 提供道家 Q 版关羽的五官、美术材质、金边云纹袍、玉葫芦、双靴和青龙偃月刀。 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/s.png` 提供游戏正面镜头、角色比例与握刀方向。 |
| `victory-01.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/master-v1.png` 左上格，用于举拳与笑容。 |
| `victory-02.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/master-v1.png` 右上格，用于收拳后抚须和微笑。 |
| `defeat-01.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/master-v1.png` 左下格，用于收肩和低头。 |
| `defeat-02.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/master-v1.png` 右下格，用于闭眼低头和落手。 |
| `result-2x2.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/victory-01.png`、`E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/victory-02.png`、`E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/defeat-01.png`、`E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/guan-yu/defeat-02.png` 共同构成两种状态各两格的透明图集。 |

原稿为 1254 × 1254 RGBA。四格均有完整刀头、刀柄与双靴。以各格靴底及双靴中线校准，缩放因子统一为 0.317。四张导出的 Alpha 取值均为 0 至 255，达到预览轮廓阈值的最后一行均为 y=224（自顶向下，首行为 0）。坐标记录见 `registration-input.json`。人物表情及两帧视觉过渡待用户验收。
