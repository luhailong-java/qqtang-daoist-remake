# 赤陶罐妖探险状态

沿用本项目原创赤陶罐妖（美术 ID 30005）的罐口、双耳、青绢围巾、木杵和苔纹。原站姿统一到导出画布，新增左右交替步、压低身子、近身顶撞、受击和败退六张。整组共用原正面偏角视图与地轴 `(192, 361)`。

七张 384 × 384 RGBA，图集 1536 × 768。清单保留每张裁切范围、脚底对位、图集矩形和哈希。四段播放用于离线审看，原生方向、状态对接和实际节拍待验。 [64 像素对照](scale-preview.png) · [步态](walk-preview.apng) · [近身动作](bump-preview.apng) · [受击](hurt-preview.apng) · [败退](defeat-preview.apng) · [图集与清单](manifest.json)

OpenAI 图像 API 槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst`、`max`。实传赤陶罐妖原稿固定身份，另传团子灯灵的迈步和轻撞原画作重心、前冲幅度的参考。母图第一行是两步和压低，第二行是顶撞、受击、败退。 [原身份画稿](../../maps/exploration/creatures/30005-master-v1.png) · [短步参考](../spring-festival-normal-animation-v1/walk-02.png) · [轻撞参考](../spring-festival-normal-bump-v1/bump-02.png) · [母图](master-v1.png) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/creatures/spring-terracotta-jar-states-v1/prepare.py --check
```
