# 诸葛亮正面胜负动作

结算使用当前诸葛亮的黑金纶巾、暖绢云袍和白羽扇。胜利画面先收扇微笑，再举扇见礼，最后恢复从容站势。落败画面先垂眼、压低羽扇，再屈身行礼，最后保持低首。对应对局已有的 `finished` 事件和 `winnerTeam`；现有平局图标继续用于平局。

| 结果 | 三张 256 × 256 RGBA | 单次预览 |
| --- | --- | --- |
| 胜利 | [收扇](victory-gather.png) · [举扇见礼](victory-salute.png) · [站定](victory-settle.png) | [150／190／240 毫秒](victory-s.apng) |
| 落败 | [低扇](defeat-lower.png) · [屈身行礼](defeat-bow.png) · [低首收势](defeat-settle.png) | [160／220／265 毫秒](defeat-s.apng) |

脚底地轴为图像左上坐标 `(128,224)`，左下归一化 `(0.5,0.125)`。图集 768 × 512，上排胜利，下排落败，按帧序由左至右。画面和正式节拍待用户目验，资产供 Unity 离线接入。

`python -B assets/characters/classics-zhuge-liang-result-motion-v1/prepare.py --check` 可重切图集并逐帧核对两条 APNG 的像素和时长。 [两行对照](result-contact.png) · [图集](result-atlas.png) · [逐图实际参考](REFERENCE_IMAGES.md) · [时间及坐标清单](manifest.json)
