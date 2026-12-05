# 孙悟空四向淘汰过程实际参考

采用的第二稿生成前，以下五张图已逐张实际打开，并按表中次序直接传入。第 5 张是原淘汰末帧四格母图，包含东、北、西、南对应的四张独立导出。

| 编号 | 实际传入的参考图绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/e.png` | 东向站姿向右侧颜、脚底和原持棒位置。 |
| B | `E:/work/qqtang-daoist-remake/assets/characters/classics-sun-wukong-eliminated-v1/eliminated-n.png` | 北向背面橘发、领巾、腰带与尾部遮挡。 |
| C | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/w.png` | 西向站姿向左侧颜和轮廓。 |
| D | `E:/work/qqtang-daoist-remake/assets/characters/classics-sun-wukong-eliminated-v1/eliminated-s.png` | 南向低垂眼睛、虎纹衣、握棒和单膝末帧。 |
| E | `E:/work/qqtang-daoist-remake/assets/characters/classics-sun-wukong-eliminated-v1/master-v1.png` | 同角色四格原图，固定暖橘发色、黄裤、朱巾、短虎纹袖、各向视角和整根赤金棒。按左上、右上、左下、右下分别含同目录的 `eliminated-e.png`、`eliminated-n.png`、`eliminated-w.png`、`eliminated-s.png` 的母图区域。 |

| 成图 | 实际引用和用途 |
| --- | --- |
| `master-v2.png` | A 至 E 全部直接输入，E 统一角色设计与四相位置。 |
| `crouch-e.png` | 五张同时传入，重点用 A 与 E 左上格衔接右侧站立和落膝。从第二稿左上切出。 |
| `crouch-n.png` | 五张同时传入，重点用 B 与 E 右上格固定背影、持棒和遮挡。从第二稿右上切出。 |
| `crouch-w.png` | 五张同时传入，重点用 C 与 E 左下格确定朝左与重心下沉。从第二稿左下切出。 |
| `crouch-s.png` | 五张同时传入，重点用 D 与 E 右下格对照正面低眉和棒身位置。从第二稿右下切出。 |
| 四张 APNG 与三相对照 | 使用同组四张新帧，另外按方向直接读取 `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/sun-wukong/` 下站姿 `e.png`、`n.png`、`w.png`、`s.png`，以及 `E:/work/qqtang-daoist-remake/assets/characters/classics-sun-wukong-eliminated-v1/` 下的四张同向淘汰末帧。完整文件路径和哈希见 `preview.seamInputs`。 |

第一稿生成调用未带有效图像附件，封存且未使用。 [第二稿提交](submission-v2.json) · [第二稿的来源哈希](master-v2.png.generation.json) · [第一稿提交记录](submission-v1.json)
