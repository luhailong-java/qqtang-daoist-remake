# 云角玉犀动作包

沿用项目原创云角玉犀。现有登记使用首领实体 ID `30014`，关联 `1606 / pve06_8.map`。独角、玉锤、金云纹和右前三分之四视角统一。站姿从已有原图按共同地轴导出，其余六张为新画稿。 [首领登记和原图](../../maps/exploration/creatures/boss-extension/README.md)

| 状态 | 单帧 | 离线观察 |
| --- | --- | --- |
| 站姿 | `stand.png` | 原站姿导出 |
| 移动 | `walk-a.png`、`walk-b.png` | 两步交替循环，320 毫秒 |
| 近身接触 | `anticipate.png`、`contact.png` | 压身、短探及复位，520 毫秒 |
| 受击 | `hit.png` | 后坐、闭眼和复位，375 毫秒 |
| 离场 | `defeated.png` | 受力后降低重心，玉锤落地，510 毫秒 |

七张皆为 384 × 384 RGBA，图集 1536 × 768。地面锚点从左上计量为 `(192,361)`，从左下计量为 `(0.5,23/384)`。深浅底对照使用 112 和 64 像素。播放节拍、运行接入和用户目验待完成。 [图集](state-atlas.png) · [缩放对照](scale-preview.png) · [步行](walk-preview.apng) · [近身接触](contact-preview.apng) · [受击](hit-preview.apng) · [离场](defeat-preview.apng) · [清单](manifest.json)

离线复验覆盖原画哈希、透明、共同地轴、七帧图集回切及四段 APNG 的逐帧像素和节拍。

```sh
python -B assets/creatures/spring-cloudhorn-rhino-states-v1/prepare.py --check
```
