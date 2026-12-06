# 正式地图炼炉与火盆

青液炼炉有六帧。勺柄依次侧转、下探和抬起，形成一轮完整的搅动，气泡随动作起落。蓝焰火盆有五帧，保留独立的焰形变化。两个图元均沿用项目已归档的同编号原创动作画稿。 [原生尺寸预览](native-contact.png)

两套动作分别绑定 `object/mapElem/common/elem39_stand.img`（17039）和 `object/mapElem/common/elem46_stand.img`（17046）。以炉身为参照调整上半部的动作范围，保留原生落点、逐帧偏移、帧数和透明像素覆盖。两种透明度阈值下的轮廓边界偏差均在 1 像素内，最大面积偏差低于 11%。 [逐帧记录](render-evidence.json) · [原生合同](source-geometry.json)

在仓库根目录运行 `python -B assets/maps/spring-native-production-cauldrons-v1/prepare.py --check` 即可从已有原创画稿重建。加 `--verify-source` 可同时检查固定本地参考包的原生规格。

两条原生路径均已装入指定原生客户端并逐帧读回。隔离试装通过二次安装与精确恢复。实机动态与遮挡待用户验收。 [安装回执](installation-receipt.json)
