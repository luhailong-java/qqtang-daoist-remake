# 春灯道场朱砂礼匣破坏动作

朱砂礼匣沿用春灯道场当前闭合箱的朱漆、金云纹、盘结与铜扣。新增开裂、倒塌、残片三张原画帧，对应现有 `box-broken` 事件。仍按 1×1 格叠放，地轴为左上原点像素 `(128,220)`，左下归一化 `(0.5,0.140625)`。每帧为 256 × 256 RGBA。图集从左到右排列三帧，每格 256 × 256。

[开裂](cracked.png) · [倒塌](collapsed.png) · [残片](debris.png) · [源画条](master-v1.png) · [透明图集](break-atlas.png)

[单次回放](break-preview.apng) 使用已有闭合箱起拍，接开裂、倒塌、残片、空场，依次预览 100／110／140／180／90 毫秒。[春灯道场底图对照](court-scale-preview.png) 展示 64、48、32 像素的画面。逐帧导出及尺寸记录在 [清单](manifest.json)。画面及正式节拍待目验，接入分工沿用现有交接。

复验命令为 `python -B assets/maps/spring-festival-gift-crate-break-v1/prepare.py --check`，核对透明边、对齐、图集重切及回放帧序和像素。
