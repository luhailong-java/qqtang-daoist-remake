# 《灵葫大作战》春节角色胜负过渡

关羽、林冲、孙悟空和赵云各增加胜利与落败两张正面中间姿态，共 8 张 256 × 256 RGBA。每条预览按已有首帧、此次中间帧、已有尾帧播放，4 位角色合计 8 条三相预览，使用原结算的 16 张首尾姿态。

| 角色 | 新帧和预览 | 逐图参考 |
| --- | --- | --- |
| 关羽 | [资源规格](../assets/characters/classics-guan-yu-result-transitions-v1/README.md) · [三相对照](../assets/characters/classics-guan-yu-result-transitions-v1/three-phase-preview.png) | [参考和用途](../assets/characters/classics-guan-yu-result-transitions-v1/REFERENCE_IMAGES.md) |
| 林冲 | [资源规格](../assets/characters/classics-lin-chong-result-transitions-v1/README.md) · [三相对照](../assets/characters/classics-lin-chong-result-transitions-v1/contact.png) | [参考和用途](../assets/characters/classics-lin-chong-result-transitions-v1/REFERENCE_IMAGES.md) |
| 孙悟空 | [资源规格](../assets/characters/classics-sun-wukong-result-transitions-v1/README.md) · [三相对照](../assets/characters/classics-sun-wukong-result-transitions-v1/result-transition-contact.png) | [参考和用途](../assets/characters/classics-sun-wukong-result-transitions-v1/REFERENCE_IMAGES.md) |
| 赵云 | [资源规格](../assets/characters/classics-zhao-yun-result-transitions-v1/README.md) · [三相对照](../assets/characters/classics-zhao-yun-result-transitions-v1/result-transition-contact.png) | [参考和用途](../assets/characters/classics-zhao-yun-result-transitions-v1/REFERENCE_IMAGES.md) |

各组各带一张 512 × 256 RGBA 两格图集，地面轴沿用 `(128,224)` 左上像素坐标，Unity 若使用左下归一化坐标可采用 `(0.5,0.125)`。母图、切片、坐标、实际参考和重放脚本随组交付。透明边界、逐像素切片复原、三相帧序和预览节拍已离线检查。画面目验和游戏正式节拍待确认。
