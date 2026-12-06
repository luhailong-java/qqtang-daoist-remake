# 原生对局玩家定位箭头

以翡翠向下箭头指向角色，外加独立的暖金定位光。客户端的 `effect/playerArrow.eff` 有两条轨道，`magic128` 持续显示箭头，`magic127` 由现有轨道淡出再亮起。保留两条原生资源各六帧的尺寸、带符号坐标及顺序。金光中心按原创箭头的相对挂点减淡，避免掩住指向。[三种底色预览](native-contact.png) · [原生轨道与帧窗证据](source-geometry.json)

原生读回检查确认 12 个非空帧位。A8 和 A32 的轮廓边最大相差 1 像素，可见面积最大相差 9.36%，两条轨道的图像都保留独立帧。道场、浅沙及红铜背景上的静态接合可查看拼图，实际调用和实速待在客户端验收。[逐帧读回](render-evidence.json)

透明母版使用 OpenAI API Key 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst` 与 `max` 画质生成，实际传入项目的原创玉砖和玉纹主按钮。`python -B assets/native-client-effects/spring-native-player-locator-v1/prepare.py --check` 可逐字节复验输出，有固定源包时加 `--verify-source` 可复核调用证据及源帧窗。[母版](master.png) · [生成回执](master.png.generation.json) · [提示词](prompt-v1.txt) · [玉砖参考](../../maps/common/pieces/17137-jade-left-arrow-tile.png) · [玉纹主按钮参考](../../ui/jade-parchment-v1/jade-primary.png)

箭头与光环已装入指定原生客户端并读回 12 个帧位。隔离试装验证了重复安装和精确恢复。 [安装回执](installation-receipt.json)
