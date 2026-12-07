# 赵云四向抱包

单手竖执红缨枪，另一手托住包子。包子保留在能看见的手和斗篷外侧，银盔和白色盔翎延续原有造型。 四张均为 256 × 256 RGBA，真实可见靴底按同一地轴 `(128, 224)` 配准。

| 朝向 | 原生尺寸画稿 | 站姿与抱包对照 |
| --- | --- | --- |
| 东 | [抱包图](carry-e.png) | [站姿切换](e-pose-preview.apng) |
| 北 | [抱包图](carry-n.png) | [站姿切换](n-pose-preview.apng) |
| 西 | [抱包图](carry-w.png) | [站姿切换](w-pose-preview.apng) |
| 南 | [抱包图](carry-s.png) | [站姿切换](s-pose-preview.apng) |

图集为 512 × 512，左上东、右上北、左下西、右下南。四张图都已画入包子，接入 `player.carrying` 时应使用对应姿势及其包子画面。切换示例按 180、540、180 毫秒展示站姿、抱包、站姿。正式玩法触发、叠层与播出待实机确认。 [抱包图集](carry-atlas.png) · [110 和 55 像素场景对照](scale-preview.png) · [使用索引与画迹坐标](manifest.json)

[原生母稿](master-v1.png) · [实传参考及用途](REFERENCE_IMAGES.md) · [生成记录](master-v1.png.generation.json)
