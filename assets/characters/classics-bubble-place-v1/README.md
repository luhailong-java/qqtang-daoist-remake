# 四位常用角色的春节放泡关键帧

关羽、林冲、孙悟空和赵云各有东、北、西、南一张手绘放泡关键帧。弯膝降低重心，空手贴近地面放置糖泡，另一只手保留角色原有道具。用于对局已有的 `bubble-placed` 表现事件。泡体与尾迹使用独立图件。

各方向帧为 256 × 256 RGBA，脚底地轴为图像左上原点像素 `(128,224)`，换成左下归一化为 `(0.5,0.125)`。每人的图集为 512 × 512，左上东、右上北、左下西、右下南。原画和导出坐标留在清单。共同缩放保留同角色的帧间体量，导出按两靴之间的地面位置对齐。

以下单次预览在原站姿、伸掌、恢复站姿三相各播放 100、160、160 毫秒。画风、节拍与实际场景的遮挡待用户目验，Unity 接入沿用项目分工。

| 人物 | 东 | 北 | 西 | 南 |
| --- | --- | --- | --- | --- |
| 关羽 | [东向 PNG](guan-yu/place-e.png) · [回放](guan-yu/e-place-preview.apng) | [北向 PNG](guan-yu/place-n.png) · [回放](guan-yu/n-place-preview.apng) | [西向 PNG](guan-yu/place-w.png) · [回放](guan-yu/w-place-preview.apng) | [南向 PNG](guan-yu/place-s.png) · [回放](guan-yu/s-place-preview.apng) |
| 林冲 | [东向 PNG](lin-chong/place-e.png) · [回放](lin-chong/e-place-preview.apng) | [北向 PNG](lin-chong/place-n.png) · [回放](lin-chong/n-place-preview.apng) | [西向 PNG](lin-chong/place-w.png) · [回放](lin-chong/w-place-preview.apng) | [南向 PNG](lin-chong/place-s.png) · [回放](lin-chong/s-place-preview.apng) |
| 孙悟空 | [东向 PNG](sun-wukong/place-e.png) · [回放](sun-wukong/e-place-preview.apng) | [北向 PNG](sun-wukong/place-n.png) · [回放](sun-wukong/n-place-preview.apng) | [西向 PNG](sun-wukong/place-w.png) · [回放](sun-wukong/w-place-preview.apng) | [南向 PNG](sun-wukong/place-s.png) · [回放](sun-wukong/s-place-preview.apng) |
| 赵云 | [东向 PNG](zhao-yun/place-e.png) · [回放](zhao-yun/e-place-preview.apng) | [北向 PNG](zhao-yun/place-n.png) · [回放](zhao-yun/n-place-preview.apng) | [西向 PNG](zhao-yun/place-w.png) · [回放](zhao-yun/w-place-preview.apng) | [南向 PNG](zhao-yun/place-s.png) · [回放](zhao-yun/s-place-preview.apng) |

复验命令为 `python -B assets/characters/classics-bubble-place-v1/prepare.py --check`。检查实传参考、母图及工具回执的哈希，读取 PNG 透明边和落地位置，重切图集并逐帧核对 APNG 像素与时长。

[站姿与放泡并排](place-contact.png) · [逐图参考、完整提示及生成回执](REFERENCE_IMAGES.md) · [规格与逐帧坐标](manifest.json)
