# 四位常用角色的放泡图实际参考

四次调用使用宿主内置图像工具，通过图像参数逐张传入本地文件。工具调用未使用 API Key，返回未提供实际模型和质量。项目配置目标为 Images 2.6 Sunburst 和 high，无法从本次工具回执确认。

| 编号 | 实传参考绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/characters/classics-independent-battle-v1/direction-preview.png` | 该角色的现有四向站姿和游戏镜头 |
| B1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/guan-yu/diagnostic-128.png` | 关羽的五官、服饰、配色和随身道具 |
| B2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/lin-chong/diagnostic-128.png` | 林冲的五官、服饰、配色和随身道具 |
| B3 | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/sun-wukong/diagnostic-128.png` | 孙悟空的五官、服饰、配色和随身道具 |
| B4 | `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/zhao-yun/diagnostic-128.png` | 赵云的五官、服饰、配色和随身道具 |
| C | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhuge-liang-bubble-place-v1/place-contact.png` | 放泡伸掌与弯膝动作、脚底对齐 |

| 成图 | 实传参考与用途 | 提示与生成记录 |
| --- | --- | --- |
| [关羽母图](guan-yu/master-v1.png) | A、B1、C，锁定四向、造型和放泡动作 | [完整提示](guan-yu/prompt-v1.txt) · [回执与哈希](guan-yu/master-v1.png.generation.json) |
| [林冲母图](lin-chong/master-v1.png) | A、B2、C，锁定四向、造型和放泡动作 | [完整提示](lin-chong/prompt-v1.txt) · [回执与哈希](lin-chong/master-v1.png.generation.json) |
| [孙悟空母图](sun-wukong/master-v1.png) | A、B3、C，锁定四向、造型和放泡动作 | [完整提示](sun-wukong/prompt-v1.txt) · [回执与哈希](sun-wukong/master-v1.png.generation.json) |
| [赵云母图](zhao-yun/master-v1.png) | A、B4、C，锁定四向、造型和放泡动作 | [完整提示](zhao-yun/prompt-v1.txt) · [回执与哈希](zhao-yun/master-v1.png.generation.json) |
| [关羽东向](guan-yu/place-e.png) | A 的关羽东向、B1 的人物形象、C 的右侧脸和向右伸掌 | 切自关羽母图 |
| [关羽北向](guan-yu/place-n.png) | A 的关羽北向、B1 的人物形象、C 的纯背面与侧伸掌 | 切自关羽母图 |
| [关羽西向](guan-yu/place-w.png) | A 的关羽西向、B1 的人物形象、C 的左侧脸和向左伸掌 | 切自关羽母图 |
| [关羽南向](guan-yu/place-s.png) | A 的关羽南向、B1 的人物形象、C 的正面与近地伸掌 | 切自关羽母图 |
| [林冲东向](lin-chong/place-e.png) | A 的林冲东向、B2 的人物形象、C 的右侧脸和向右伸掌 | 切自林冲母图 |
| [林冲北向](lin-chong/place-n.png) | A 的林冲北向、B2 的人物形象、C 的纯背面与侧伸掌 | 切自林冲母图 |
| [林冲西向](lin-chong/place-w.png) | A 的林冲西向、B2 的人物形象、C 的左侧脸和向左伸掌 | 切自林冲母图 |
| [林冲南向](lin-chong/place-s.png) | A 的林冲南向、B2 的人物形象、C 的正面与近地伸掌 | 切自林冲母图 |
| [孙悟空东向](sun-wukong/place-e.png) | A 的孙悟空东向、B3 的人物形象、C 的右侧脸和向右伸掌 | 切自孙悟空母图 |
| [孙悟空北向](sun-wukong/place-n.png) | A 的孙悟空北向、B3 的人物形象、C 的纯背面与侧伸掌 | 切自孙悟空母图 |
| [孙悟空西向](sun-wukong/place-w.png) | A 的孙悟空西向、B3 的人物形象、C 的左侧脸和向左伸掌 | 切自孙悟空母图 |
| [孙悟空南向](sun-wukong/place-s.png) | A 的孙悟空南向、B3 的人物形象、C 的正面与近地伸掌 | 切自孙悟空母图 |
| [赵云东向](zhao-yun/place-e.png) | A 的赵云东向、B4 的人物形象、C 的右侧脸和向右伸掌 | 切自赵云母图 |
| [赵云北向](zhao-yun/place-n.png) | A 的赵云北向、B4 的人物形象、C 的纯背面与侧伸掌 | 切自赵云母图 |
| [赵云西向](zhao-yun/place-w.png) | A 的赵云西向、B4 的人物形象、C 的左侧脸和向左伸掌 | 切自赵云母图 |
| [赵云南向](zhao-yun/place-s.png) | A 的赵云南向、B4 的人物形象、C 的正面与近地伸掌 | 切自赵云母图 |

图集直接拼接各自的新帧。每向回放另用实际运行站姿 `assets/characters/classics-independent-battle-v1/<人物>/<方向>.png` 对照首尾。原图路径、提交参数和返回记录由各母图侧车文件索引。
