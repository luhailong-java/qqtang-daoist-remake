# 林冲淘汰过渡逐图参考

八张原项目图已分别打开。每向的一对原站姿与单膝末帧共同作为该向过渡的目标边界。分为东／北、西／南两次提交，每次直接传入四张，以符合宿主最多五个图片输入的限制。无参考拼图。

| 标记 | 实际参考绝对路径 | 用途 |
| --- | --- | --- |
| E 首 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/e.png` | 右侧面站姿的鼻尖、持枪侧与起始重心 |
| E 尾 | `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-eliminated-v1/eliminated-e.png` | 右侧面单膝动作的下沉量、枪杆前倾、红带垂向 |
| N 首 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/n.png` | 背面帽带、护肩、两靴和观者右侧的武器 |
| N 尾 | `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-eliminated-v1/eliminated-n.png` | 背面低肩、收膝和靴底终点 |
| W 首 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/w.png` | 左侧鼻尖、蓝帽带和长枪起始握位 |
| W 尾 | `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-eliminated-v1/eliminated-w.png` | 左侧单膝终点、前靴与近侧手位置 |
| S 首 | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/lin-chong/s.png` | 正面襟、胡须、腰带及观者左侧握枪 |
| S 尾 | `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-eliminated-v1/eliminated-s.png` | 正面身体下沉、末帧枪向与靴的位置 |

| 成图 | 逐图参考和用途 |
| --- | --- |
| `master-en-v1.png` | 顺序直传上表 E 首、E 尾、N 首、N 尾。左格保持右侧面枪侧，右格保持背面帽带和右侧长枪。 |
| `master-ws-v1.png` | 顺序直传上表 W 首、W 尾、S 首、S 尾。左格保持左侧鼻尖，右格保持正襟。 |
| `elimination-mid-e.png` | E 首、E 尾约束主要重心和红缨枪，N 首尾用于同角色笔触比例。切片自 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-elimination-motion-v1/master-en-v1.png` 左格。 |
| `elimination-mid-n.png` | N 首、N 尾约束背部肩线和持枪侧，E 首尾用于同角色比例。切片自 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-elimination-motion-v1/master-en-v1.png` 右格。 |
| `elimination-mid-w.png` | W 首、W 尾约束鼻尖、支撑靴和握枪轴，S 首尾用于服饰颜色。切片自 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-elimination-motion-v1/master-ws-v1.png` 左格。 |
| `elimination-mid-s.png` | S 首、S 尾约束屈膝、正面服饰和左侧枪，W 首尾用于同角色比例。切片自 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-elimination-motion-v1/master-ws-v1.png` 右格。 |
| `elimination-mid-atlas.png` | 精确复拼上表四帧，按 E、N、W、S 装配。 |
| `direction-comparison.png` | 使用上表八张绝对路径的首尾原帧及本批四张过渡帧，逐向对照落地、朝向和运动深度。 |
| `elimination-motion-preview.apng` | 使用八张首尾原帧与本批四张过渡，按站姿、下沉、单膝的相位生成离线动图。 |
| `attachment-check.png` | 使用本批四张过渡帧，覆盖显示可见枪握、支撑靴和枪尾取样点。 |
