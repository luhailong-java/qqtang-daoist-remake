# 赵云结算过渡姿态逐图参考

生成前已逐张打开四个现有角色帧，并按下表次序直接把文件传入图像工具。一次工具调用绘制左右两格。工具输入、原始返回和采集结果分别在 [submission-v1.json](submission-v1.json)、[result-v1.json](result-v1.json) 和 [master-v1.png.generation.json](master-v1.png.generation.json)。本次没有把参考另做拼图。

## 参考图绝对路径

| 编号 | 直接提交的文件 | 在母图中的用途 |
| --- | --- | --- |
| V1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/zhao-yun/victory-01.png` | 胜势起点，拳在脸侧。正面脸、头盔、持枪侧和站姿共用参考。 |
| V2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/zhao-yun/victory-02.png` | 胜势终点，拳收胸前。确认右手持枪动作和双靴位置。 |
| D1 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/zhao-yun/defeat-01.png` | 落败起点，肩放低、目光下垂。看空手、眼眉和腰结。 |
| D2 | `E:/work/qqtang-daoist-remake/assets/characters/classics-result-poses-v1/zhao-yun/defeat-02.png` | 落败终点，闭眼停驻。确定半合眼轨迹、枪位和双靴。 |
| M | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-result-transitions-v1/master-v1.png` | 图像工具生成并原样归档的透明母图，左格为胜、右格为败。 |
| VM | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-result-transitions-v1/victory-mid.png` | 胜利新中相，图集和动图使用这一导出。 |
| DM | `E:/work/qqtang-daoist-remake/assets/characters/classics-zhao-yun-result-transitions-v1/defeat-mid.png` | 落败新中相，图集和动图使用这一导出。 |

## 每个产物的实际输入

| 成图 | 实际使用与用途 |
| --- | --- |
| [master-v1.png](master-v1.png) | 工具直接输入 V1、V2、D1、D2。V1、V2 决定左格收拳，D1、D2 决定右格眼睑，四张共同约束正面轮廓和持枪姿态。 |
| [victory-mid.png](victory-mid.png) | 工具同时收到 V1、V2、D1、D2，胜姿主要比对 V1 与 V2 的拳头位置。离线裁切 M 左格，对照 V1、V2 校正双靴。 |
| [defeat-mid.png](defeat-mid.png) | 工具同时收到 V1、V2、D1、D2，败姿主要比对 D1 与 D2 的眼睑。离线裁切 M 右格，对照 D1、D2 校正双靴。 |
| [result-transitions-atlas.png](result-transitions-atlas.png) | 离线原像素拼接 VM 与 DM，左胜右败。 |
| [victory-preview.apng](victory-preview.apng) | 离线按 V1、VM、V2 排列，逐帧对照收拳轨迹。 |
| [defeat-preview.apng](defeat-preview.apng) | 离线按 D1、DM、D2 排列，逐帧对照眼睑变化。 |
| [result-transition-contact.png](result-transition-contact.png) | 离线拼接 V1、VM、V2 和 D1、DM、D2，统一画出靴底位置供查看。 |

工具原始文件保存在 `C:/Users/luyua/.codex/generated_images/01a2436a-09f3-7290-8796-3f88c207b554/exec-d76a3dbc-a255-408a-962b-ff12970644d2.png`。归档母图同源同字节，SHA-256 为 `21f2e3f8797ac666fcf47b7c2dbb0da0b950f07dd944d654050cd885a154cb06`。
