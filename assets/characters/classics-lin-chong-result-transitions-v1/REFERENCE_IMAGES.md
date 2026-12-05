# 林冲结算中间姿态参考图

四张项目自有道家 Q 版林冲结算帧分别打开核看，并按下列顺序直接作为同一次图像生成的四个输入。没有创建参考拼图。`master-v1.png` 左格为胜利、右格为落败。

| 输入顺序 | 参考图绝对路径 | 胜利中间姿态用途 | 落败中间姿态用途 |
| --- | --- | --- | --- |
| 1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/lin-chong/victory-01.png` | 举起的空手、敞开的笑口、左侧长枪和双脚支撑 | 同一角色的发冠、长枪及衣料配色 |
| 2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/lin-chong/victory-02.png` | 空手回收到胸前的位置和收敛的笑意 | 同一角色的护肩、袖口和云纹衣褶 |
| 3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/lin-chong/defeat-01.png` | 锁定鼻口胡须和持枪手位置 | 低头、眼睛尚有神光、空手靠近腿侧的起始姿态 |
| 4 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/lin-chong/defeat-02.png` | 锁定枪杆方向和双脚支撑 | 完全闭眼和空手收向腰侧的终止姿态 |

| 成图 | 实际使用的输入 |
| --- | --- |
| `master-v1.png` | 上表四张原始参考作为同次生图的实际输入，分别影响左右格。 |
| `victory-mid.png` | 上表四张通过原稿左格用于生成。直接切片来源为 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/master-v1.png` 左格。 |
| `defeat-mid.png` | 上表四张通过原稿右格用于生成。直接切片来源为 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/master-v1.png` 右格。 |
| `result-mid-2x1.png` | 无新增生图。由 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/victory-mid.png` 和 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/defeat-mid.png` 左右复拼。 |
| `victory-preview.gif` | 无新增生图。采用上表第 1、2 张原帧作头尾，插入 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/victory-mid.png`。 |
| `defeat-preview.gif` | 无新增生图。采用上表第 3、4 张原帧作头尾，插入 `E:/work/qqtang-daoist-remake/assets/characters/classics-lin-chong-result-transitions-v1/defeat-mid.png`。 |
| `contact.png` | 无新增生图。采用上表四张原帧和上表已列绝对路径的 `victory-mid.png`、`defeat-mid.png` 并排对照。 |
