# 桂灯童头饰待机循环

桂灯童 1539 同一可见视向的独立待机画稿，画面左侧是单翼，右侧是金弓、单个红心箭头和帽坠。以已确认的 O 嘴静帧起拍，新绘三张分别表现轻微含笑、闭眼和重新睁眼。四张共用 192 × 128 RGBA 预览画布，透明图集 768 × 128。 [循环预览](idle-preview.apng) · [深浅底与 41 × 26 逻辑画面](scale-preview.png) · [图集](idle-atlas.png)

| 画面 | 独立回放时长 |
| --- | ---: |
| `01-base.png` 已确认原画加透明留边 | 1180 毫秒 |
| `02-smile.png` 含笑 | 440 毫秒 |
| `03-blink.png` 闭眼 | 100 毫秒 |
| `04-open.png` 重新睁眼 | 280 毫秒 |

旧批准仅绑定位置 10、16、22 共用的静态文件。位置 10 原逻辑尺寸为 41 × 26，导出密度 4，源原始偏移 `[31, 10]`。本批逐像素保留批准画面，放在独立画布左上点 `(14, 12)`，统一图像底线 `y = 116`。这组坐标用于离线预览。2000 毫秒是独立回放节拍，源方向语义、原时序、站走循环关系和角色头部挂点待证实。新增帧的画面和节拍待目验。 [批准范围](../../../../docs/art-review-20261111/user-approval-20261112.json) · [世界头饰合同](../docs/WORLD_1539_SOURCE_CONTRACT.md) · [坐标和哈希](manifest.json)

OpenAI 图像 API 使用槽位 1（`sk-proj-...crkA`），请求 `gpt-image-2.6-sunburst` 和 `max`。实际输入包含三张项目原创图。已批准的 O 嘴帧约束左翼右弓和头饰大小，同侧位置 9 的候选图提供闭眼形状和发梢参考，身份母图提供桂花玉叶帽、栗色短发和琥珀瞳材质。三个新姿势从同一母图的左上、右上和左下裁出。 [批准静帧](../world/1539/frame-010-1539-phase10-fix-v2.png) · [同侧闭眼参考](../world/1539/frame-009-1539-e-v1.png) · [身份母图](../references/world/1539/own-appearance-master-reference.png) · [本批原稿](master-v1.png) · [提示词](prompt-v1.txt) · [生成回执](master-v1.png.generation.json)

```sh
python -B assets/items/head-adornments/spring-guideng-idle-v1/prepare.py --check
```
