# 《灵葫大作战》春节困泡与场景状态

本批交付 27 张可导入 PNG，并保存实际原稿、逐图参考、切片坐标与预览。角色、道具与界面沿用项目的道家 Q 版春节画法。

| 资源 | 本次覆盖 | 导出和逐图参考 |
| --- | --- | --- |
| 四位角色困泡 | 关羽、林冲、孙悟空、赵云各 4 张透明姿态，共 16 张。两帧表现玉泡升起和闭合，居中与左右挣动组成困中循环。每位附 1024 × 256 图集。 | [关羽](../assets/characters/classics-guan-yu-bubble-capture-v1/README.md) · [林冲](../assets/characters/classics-lin-chong-bubble-capture-v1/README.md) · [孙悟空](../assets/characters/classics-sun-wukong-bubble-capture-v1/README.md) · [赵云](../assets/characters/classics-zhao-yun-bubble-capture-v1/README.md) |
| 房间席位 | 房主、已准备、未准备，共三张 128 × 128 RGBA，中心点为 `(64,64)`。 | [席位三态](../assets/ui/spring-player-readiness-v1/README.md) |
| 水岸荷叶 | 浮稳、踏动、退没、散纹，共四张 256 × 256 RGBA，单格占地，水面锚点为 `(128,128)`。 | [水岸荷叶](../assets/maps/spring-festival-water-crossings-v1/README.md) |
| 盘龙铜灯兽 | 四张 384 × 384 步态及一套 768 × 768 图集，地面锚点为 `(192,361)`。 | [铜灯兽步行](../assets/creatures/spring-festival-boss-movement-v1/README.md) |

四位角色从站姿、入泡、困中循环到出泡和回站均有完整离线预览。用于衔接的出泡是上一批已导出的原文件。新入泡和困泡共用 `(128,224)` 地面点，闭合态共用 `(128,120)` 泡心。

本批 PNG、图集和预览已离线复验，画面与正式播放节拍待用户目验。其他角色连续动作和挂点、其余动态界面、地图及怪物仍待补齐。
