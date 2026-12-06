# 青玉护体环形成

角色取得护盾时，四段青玉弧出现，沿同一圆周合拢，卡扣闭合后接到原持盾图。素材对应 `pickup` 中的 `item: shield`。前三相各 70、75、80 毫秒，持盾图在单次预览中保留 95 毫秒。持盾状态的持续时间仍由对局状态驱动。

四张 256 × 256 RGBA，中心 `(128, 128)`，半径 72 像素的圆内全透明。图集为 1024 × 256，按弧段、合拢、扣合、持盾排序，最后一张和原持盾图逐像素一致。

OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。实际传入原持盾图用于匹配环形、云扣和金边，镇坛石用于匹配哑光青玉纹理。母图左上、右上、左下分别导出前三相，第四相直接取原持盾图。 [原持盾图](../spring-festival-v1/held-shield.png) · [镇坛石](../../ui/spring-festival-v4/court-props/ward-stone.png) · [原画](master-v1.png) · [生成回执](master-v1.png.generation.json)

按角色叠层检查了 64、32 像素表现。画面及正式节拍待目验。 [角色叠层对照](scale-preview.png) · [单次动图](shield-activation-preview.apng) · [图集](shield-activation-atlas.png) · [帧位、节拍和哈希](manifest.json)

```sh
python -B assets/effects/spring-jade-shield-activation-v1/prepare.py --check
```
