# 探险地图青崖边界

这一批补齐 `desert` 路径下用于 `pve02_8`、`pve03_8` 的 21 张不透明一层青崖和步道。两张地图分别有 44 和 18 处锚点，路径、地块占地、正负延伸格、地图及帧偏移均按原生注册数据核对。`1116`、`1127`、`1138` 在来源包里另有相同字节的条目，这次只交付在这两张地图使用的独立路径和对应 ImageID 的自有画稿。

以同 ID 的 4× 画稿缩到每格 40 像素，透明边缘使用已验收的 `2039` 青霜底纹。79 个实际相邻的地块边段通过原始色差筛查，使用自有画稿的边缘颜色做 4 像素过渡。回读 RGB565 后逐像素核对接缝和全不透明度。首帧结构字节、画布尺寸和原生路径均保存在 [来源几何](source-geometry.json)，源画稿与生成记录在同一表中逐项绑定。

[原生尺寸总览](native-contact.png)可以检查单件画稿。[pve02_8](pve02_8-native.png)与 [pve03_8](pve03_8-native.png) 是以真实格坐标和原生尺寸排出的青崖层预览，背景使用 `2039` 便于检查接缝。游戏内画面还包括底图、其他地形层和场景物件。

在仓库根目录执行以下命令，常规复验依赖 Pillow 和仓库内已提交的画稿。`--verify-source` 额外读取本地 `.artifacts/reference-inputs` 中的 v1.3.4 包、索引和发布存档。

```powershell
python assets/maps/spring-native-desert-opaque-borders-v1/prepare.py --check
python assets/maps/spring-native-desert-opaque-borders-v1/prepare.py --check --verify-source
```

追加 `--verify-client <客户端目录>` 可只读核对实际客户端的两张地图、21 条封包记录和同路径散文件。封包记录允许原始内容和本批已安装的精确产物。
