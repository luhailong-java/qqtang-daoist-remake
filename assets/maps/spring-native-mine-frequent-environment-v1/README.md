# 矿洞岩沟、转角与端口

`4013` 至 `4026` 是 14 个原生 40×40 的不透明站立图元。14 张矿洞地图的一层共有 446 处摆放。每个地址的 ImageID、单向单帧、地图偏移、帧偏移和 RGB565 头部已按 v1.3.4 包核对。`4017` 与 `4014`、`4023` 与 `4019` 分别使用相同的源包字节和自有画稿，成品也逐字节对应，各自保留在原生路径。

保留原画的青蓝岩底、转角和浅色碎石，按每张 4× 画稿边缘的透明度裁到完整岩面。358 处真实相邻中，有 338 处通过连续石纹的源色差筛查，使用自有画稿的边缘颜色做 4 像素过渡，压成 RGB565 后的对应边缘像素逐一相同。其余 20 处保留色阶过渡，两类位置都收录在来源几何。过渡范围以外的画稿中心保持原色。

[原生比例预览](native-contact.png)展示单件画稿和 `mine01_4`、`mine06_8` 的真实摆法，背景为已交付的 `4003` 矿洞地砖。游戏内仍有其他场景物件和互动层。 [地图定位与逐项来源](source-geometry.json)

在仓库根目录复验，常规复验使用 Pillow 和仓库内的资源。`--verify-source` 额外依赖 `.artifacts/reference-inputs` 中的 v1.3.4 原始包、索引及固定发布存档。

```powershell
python assets/maps/spring-native-mine-frequent-environment-v1/prepare.py --check
python assets/maps/spring-native-mine-frequent-environment-v1/prepare.py --check --verify-source
```

追加 `--verify-client <客户端目录>` 可只读检查实际客户端的地图库和 14 个封包槽位。槽位接受原始内容及本批已安装的精确产物，并检查同路径散文件。
