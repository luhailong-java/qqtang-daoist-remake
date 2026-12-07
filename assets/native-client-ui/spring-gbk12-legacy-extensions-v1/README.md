# 灵葫春灯原生字库增补

恢复原生 `res/GBK12.bmp` 中 15 个有编码依据的旧双字节字形。`A8BC` 和六个旧有汉字保留历史槽位，另八个部件沿用 GB 18030-2022 附录所列的映射。`A9F0–A9F4` 在当前原生底稿中仍缺可核对的字形语义，继续显示缺字框。 [历史编码说明](https://www.unicode.org/L2/L2003/03411-gbhkscs.pdf#page=1) · [GB 18030-2022 映射表](https://www.unicode.org/L2/L2022/22274r-disruptive-changes.pdf#page=5)

字形重新从 Noto Sans CJK SC Regular Sans2.004 栅格化。所有修改保持 2304 × 1548 单色 BMP 的槽位、行序和 6／12 像素步进；回放会把 15 个槽位恢复成原来的缺字框，并验证其余字节与上一版完全一致。 [OFL 许可](../spring-gbk12-font-v1/OFL-Noto-Sans-CJK.txt) · [预览](review.png)

在本目录运行 `python -B prepare.py --check` 从冻结的点阵重建。加 `--font <已校验的 OTF 路径>` 可同时复核点阵来源，栅格化使用上一版记录的 Pillow 和 FreeType 版本。`python -B install.py --client-root <客户端路径>` 执行只读校验。指定 `--apply` 应用新字库，指定 `--restore` 恢复上一版原创字库。

指定客户端的写入和哈希读回见 `installation-receipt.json`。回退和重复执行在隔离目录完成验证。游戏内显示仍待实机验收。
