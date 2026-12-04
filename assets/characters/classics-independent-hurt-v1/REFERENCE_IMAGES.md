# 春节版四位角色受击参考图

本批用内置图像工具生成一张透明四格母图。实际生成提示与输入写入 `submission-v1.json`，母图和引用哈希写入 `master-v1.png.generation.json`。四张运行图是每人一张近正面三分之四受击后仰瞬间，共用对局 `[128, 224]` 脚底锚点。每一人都闭紧眼睛、抬肩缩颈并举起空手。金属、布纹、道具和服装延续已采用造型。每格只有人物和手持武器，便于对局另外叠加状态反馈。画风与对局切换仍待玩家复核。

| 实际打开并传入工具的图片 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` | 从左至右固定关羽、林冲和孙悟空的脸、发冠、衣色、兵器及整体春节画风。整张是本项目已经落盘的三人造型图。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhao-yun/master-rgba.png` | 固定赵云的银盔白缨、红缨银枪、蓝绿云边斗篷及腰带。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-run-v2/two-strides.png` | 校准四名角色的游戏尺度、相对兵器大小、脚底触地与当前战斗视角。此前合成图的全部源图逐张列于 [双步参考图清单](../classics-independent-run-v2/REFERENCE_IMAGES.md)。 |

| 新成图 | 来源与用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/master-v1.png` | 实际传入上表三张参考，四象限分别为左上关羽、右上林冲、左下孙悟空、右下赵云。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/guan-yu.png` | 母图左上。沿用三人图中的道家绿袍、长髯、葫芦、关刀，经双步图核对身高和脚底，用于关羽受击。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/lin-chong.png` | 母图右上。沿用三人图的乌蓝官帽、短髭、深蓝袍和红缨枪，经双步图核对尺度，用于林冲受击。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/sun-wukong.png` | 母图左下。沿用三人图的虎裙、金箍、猴尾和金箍棒，经双步图核对尺度，用于孙悟空受击。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/zhao-yun.png` | 母图右下。沿用赵云立绘的银盔白缨、暖金纹饰、红缨枪和蓝绿斗篷，经双步图核对尺度，用于赵云受击。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-hurt-v1/preview.png` | 左侧逐一采用 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/s.png`、`E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/s.png`、`E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/s.png` 和 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/s.png` 四张站姿。右侧分别使用上方四张受击切片。 |

`prepare.py --check` 重放了 256×256 RGBA 导出、参考哈希、Alpha 边界和同一脚底锚点。四张可见 Alpha 下缘均为 `225`（排除式矩形边界），上缘落在 `48–53`。逐图源象限、脚跟采样位置、腰带轴和实际边界见 `readback.json`。当前仅有这一张闪退姿势，没有完整多方向受击周期的目验结论。
