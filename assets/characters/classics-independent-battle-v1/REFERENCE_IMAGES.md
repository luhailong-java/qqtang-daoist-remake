# 独立对局四向站姿的逐图来源

各张运行图读取指定的透明彩绘母版，完整截取对应格，等比缩放并定位靴底中心。方向和脚底锚点随[运行清单](manifest.json)和[重放核验](verification.json)保存。全套使用 256×256 RGBA、脚底锚点 `[128,224]`。这些是四向站姿，跑动、施放、受击、困泡和其他连续动作仍需单独绘制与验收。

| 运行成图绝对路径 | 直接图像来源与用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/e.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` 左上格，关羽向右轮廓、绿巾长髯和关刀 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/n.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` 右上格，关羽向后，头巾系结和后袍 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/w.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` 左下格，关羽向左轮廓和持刀 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/guan-yu/s.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` 右下格，关羽正面和玉葫芦 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/e.png` | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` 左上格，林冲朝右、乌冠和红缨枪 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/n.png` | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` 右上格，武冠后形、巾尾与后袍 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/w.png` | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` 左下格，林冲朝左、短髯和单尖枪 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/s.png` | `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` 右下格，林冲正面、青灰袍和束腰 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/e.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` 左上格，孙悟空朝右、金箍棒和猴尾 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/n.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` 右上格，后脑、后衣和猴尾 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/w.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` 左下格，孙悟空朝左、猴相与棒形 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/s.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` 右下格，孙悟空正面、金箍红巾虎裙 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/e.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png` 左上格，赵云朝右、白缨和持枪 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/n.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png` 右上格，赵云真后视、银盔后形和青蓝披风 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/w.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png` 左下格，赵云朝左、红缨长枪和银甲轮廓 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/s.png` | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png` 右下格，赵云正面、玉扣、腰带和长枪 |

角色槽位对应 `maomao` → 关羽、`asha` → 林冲、`wukong` → 孙悟空、`titan` → 赵云。总览 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/direction-preview.png` 拼接上表 16 张运行图，横向顺序为右、后、左、前。各方向逐个读取母图上各自的格子。

### 关羽母图的实际生成参考

- `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/guan-yu/master-v1.png` 固定关羽的脸、绿巾、服饰和兵器。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` 沿用已批三英雄造型和共同道家 Q 版笔触。
- `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png` 参照四格构图和四向次序。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/references/role-01-source-four-views.png` 当时仅供识别方向。源拼图包含的每张原图、组件和哈希索引见[关羽母图实际输入记录](../classics-turnarounds-v1/guan-yu/REFERENCE_IMAGES.md)。

### 林冲母图的实际生成参考

- `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/lin-chong/master-rgba.png` 固定林冲的脸、青灰武袍、短髯、乌冠和枪。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` 锁定批准造型和共同绘画风格。
- `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/source-role15/guides/role15-full-stand-registered.png` 当时仅供核对方向和结构。
- `E:/work/qqtang-daoist-remake/assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/source-role15/guides/role15-eight-stand-layers.png` 当时仅供识别四向的结构关系。两份源拼图的组件原图路径见[林冲批次实际输入记录](../../native-client-characters/player-pilot-v1/classics-production-plan-20261129/REFERENCE_IMAGES_FIRST_BATCH_20261129.md)。

### 孙悟空母图第二版的实际编辑输入

- `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v1.png` 为实际编辑对象。扩大透明间距并保持完整身形、兵器和尾巴。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/sun-wukong/master-v1.png` 固定猴相、金箍、衣着、色彩和金箍棒。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` 保持已批准造型和同一画风。完整输入和第一版参考链见[孙悟空母图实际输入记录](../classics-turnarounds-v1/sun-wukong/REFERENCE_IMAGES.md)。

### 赵云母图的实际生成参考

新成图 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png` 由内置图像工具生成。母图已实际查看，右、后、左、前方向及白缨、银甲、青蓝披风、红缨长枪完整。Alpha ≥8 时最小格边间距为 43 像素，低于请求中的 13% 余量，运行图仍保留完整可见轮廓。 [实际提交与提示词](zhao-yun/submission-v1.json) · [方向检查](zhao-yun/semantic-readback.json)

- `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhao-yun/master-rgba.png` 固定银盔白缨、脸型、青披风、银甲和红缨枪。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` 参照完整四向的四格构图、武器留白和方向次序。
- `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` 沿用用户批准的共同道家 Q 版线条、暖金和玉质表现。原图完整布局及上游输入见[三英雄实际输入记录](../classics-preview-v1/REFERENCE_IMAGES.md)。

四套独立运行图已逐字节重放验证。原生资源和用户视觉验收应独立记录。
