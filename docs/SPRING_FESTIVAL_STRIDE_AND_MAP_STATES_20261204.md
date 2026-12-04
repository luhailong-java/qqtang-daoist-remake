# 《灵葫大作战》春节跑步过渡与场景状态

本批交付 27 张可导入 PNG。原始母图、实际图像参考、生成实参、坐标和复验预览随各组保存。

| 资源 | 交付范围 | 导出与逐图参考 |
| --- | --- | --- |
| 四位角色正背跑步 | 关羽、林冲、孙悟空、赵云各补 4 张 256 × 256 RGBA。正面和背面分别使用原着地 A、新腾空 A、原着地 B、新腾空 B 串起四相跑步。新帧各角色附一张 512 × 512 透明图集。 | [关羽](../assets/characters/classics-guan-yu-s-n-air-phases-v1/README.md) · [林冲](../assets/characters/classics-lin-chong-s-n-air-phases-v1/README.md) · [孙悟空](../assets/characters/classics-sun-wukong-s-n-air-phases-v1/README.md) · [赵云](../assets/characters/classics-zhao-yun-s-n-air-phases-v1/README.md) |
| 地图预览提示 | 载入中、预览就绪、载入失败 3 张 128 × 128 RGBA。锚点 `(64,64)`，在 16 像素灰度下也核对了符号。 | [地图预览三态](../assets/ui/spring-map-preview-states-v1/README.md) |
| 雪地青铜火盆 | 旺火、裂口余火、熄灭倾盆、贴地残片 4 张 256 × 256 RGBA。单格占地，锚点 `(128,220)`。 | [雪地火盆四态](../assets/maps/spring-festival-snow-braziers-v1/README.md) |
| 盘龙铜灯兽受击 | 低伏受击、后坐、回正和复位 4 张 384 × 384 RGBA，与步行共用 `(192,361)` 地面点。附 768 × 768 图集与单次 APNG。 | [铜灯兽受击](../assets/creatures/spring-festival-boss-hit-v1/README.md) |

角色跑步从左上计量共用虚拟地面点 `(128,224)`。两侧腾空测点、透明切片坐标、实际帧序与预览时间见各角色清单。关羽和林冲的正面第二腾空相、赵云的背面第二腾空相另补画以保证左右脚交替，原始四格与补画母图均已保存。

本批完成离线核验。画面与正式节拍待目验，四位角色横向跑步中间帧、其他角色动作、其余界面及地图和怪物仍待制作。
