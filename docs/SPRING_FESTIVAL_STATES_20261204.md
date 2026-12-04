# 《灵葫大作战》春节动态美术

本批交付 35 张可导入 PNG。动作和环境状态使用原有项目的道家 Q 版春节画法，各组保留原始生图、提交参数、切片与逐图实际参考。

## 已导出并通过离线检查

| 范围 | 实际覆盖与坐标 | 资源和参考 |
| --- | --- | --- |
| 连接提示 | 在线、重连中和连接失效三态，共 3 张 128 × 128 RGBA；锚点 `(64,64)`，查看了 16、24、44 像素大小。 | [联网三态](../assets/ui/spring-network-states-v1/README.md) |
| 角色出泡 | 关羽、林冲、孙悟空、赵云各 4 张，共 16 张 256 × 256 RGBA，分别为泡沿开裂、泡壁打开、落地、收势。四套图集均为 1024 × 256。 | [关羽](../assets/characters/classics-guan-yu-bubble-escape-v1/README.md) · [林冲](../assets/characters/classics-lin-chong-bubble-escape-v1/README.md) · [孙悟空](../assets/characters/classics-sun-wukong-bubble-escape-v1/README.md) · [赵云](../assets/characters/classics-zhao-yun-bubble-escape-v1/README.md) |
| 团子灯灵 | 步行 4 帧、受击恢复 4 帧，共 8 张 384 × 384 RGBA、两套 768 × 768 图集。两组共用 `(192,361)` 脚底。 | [步行](../assets/creatures/spring-festival-normal-animation-v1/README.md) · [受击恢复](../assets/creatures/spring-festival-normal-hit-v1/README.md) |
| 水岸莲灯石墩 | 完好、开裂、破碎、贴地残迹四态。共 4 张 256 × 256 RGBA，单格占地，地面点为 `(128,220)`。 | [水岸四态](../assets/maps/spring-festival-water-states-v1/README.md) |
| 通用碎泡 | 环裂、左右打开、碎崩及残迹淡出，共 4 张 256 × 256 RGBA，中心锚点 `(128,128)`。四帧的中央 64 × 64 保持透明。 | [碎泡与预览](../assets/effects/spring-bubble-break-v1/README.md) |

四位角色共用 `(128,224)` 地面锚点。每帧的格内坐标、胸口、底部靴点、适用帧的泡心和收势握持点见各角色清单。由左上计量的像素坐标和从左下计量的归一化轴心同时给出。

## 待验与剩余

本批动作和状态适用于美术资源接入，最终画面及正式播放节拍待用户目验。其他动态页面、角色困入和困中循环、其余角色动作及装扮挂点、其他地图全态和怪物仍待制作。已交付的水岸石墩为单个对象的状态组，整个水面场地的道具家族仍有缺项。
