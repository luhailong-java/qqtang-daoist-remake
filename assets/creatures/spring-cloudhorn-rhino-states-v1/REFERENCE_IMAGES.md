# 云角玉犀动作的实际参考

实际传入以下五张项目图片。云角玉犀原画决定造型；铜灯兽图用于步态、重心与姿态的动作参考。生成请求使用 OpenAI 图像 API 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst` 与 `max` 画质。 [原画母图](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

| 图片 | 用途 |
| --- | --- |
| [云角玉犀原站姿](../../maps/exploration/creatures/boss-extension/30014-master-v1.png) | 独角、玉锤、玉色、金云纹和右前三分之四视角 |
| [铜灯兽步行](../spring-festival-boss-movement-v1/walk-03.png) | 支撑脚落地与步幅的动势 |
| [铜灯兽近身接触](../spring-festival-boss-bump-v1/bump-02.png) | 身体前压和接触读形 |
| [铜灯兽受击](../spring-festival-boss-hit-v1/hit-01.png) | 受击时躯干压低的动势 |
| [铜灯兽离场](../spring-festival-boss-defeat-v1/defeat-04.png) | 低重心、闭眼和落地的读形 |

新增母图从左至右、从上到下为两步、蓄势、接触、受击、离场。每张的裁切和可见地面采样点记录在清单中。 [配准数据](registration.json) · [导出清单](manifest.json)
