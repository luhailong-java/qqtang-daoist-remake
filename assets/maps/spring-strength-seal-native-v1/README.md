# 镇山力印原生三相

图元 17025 保留原创符盘的金缘、青玉和朱绳。静置相保留完整符盘，蓄光相加青玉涟纹，全亮相加金绿外焰与少量金屑。原生尺寸预览对照矿洞石地与城镇木地。 [原生读回预览](native-contact.png) · [三个符盘原稿](../spring-festival-mountain-strength-seal-v1/README.md)

三个原生图像窗口为 40 × 40、84 × 73、111 × 88，带符号偏移依次为 `[2, 7]`、`[-22, -17]`、`[-36, -32]`。符盘在三相中共用同一地图坐标。本批保留一方向、三帧位及 RGB565 和透明度平面。地图静态数据记录了 `mine14_8.map` 与 `mine15_8.map` 的第 1 层 `(7,6)`，以及 `town15_8.map` 的第 1 层 `(7,0)`。

生成时实际使用项目 OpenAI API Key 槽位 1，掩码 `sk-proj-...crkA`，模型 `gpt-image-2.6-sunburst`，请求画质 `max`。参考图为项目原创的全亮符盘。 [参考图](../spring-festival-mountain-strength-seal-v1/strength-seal-peak.png) · [实际提示词](prompt-v1.txt) · [生成回执](fx-master-v1.png.generation.json)

原生文件已通过格式、已知帧偏移、透明边缘和 RGB565 量化复验。两相外焰的可见范围逐步扩大，符盘位置保持一致。正式播放时序与实机画面待验。 [原生文件与逐帧清单](manifest.json)

```powershell
python -B assets/maps/spring-strength-seal-native-v1/prepare.py --check
python -B assets/maps/spring-strength-seal-native-v1/prepare.py --check --verify-source
```

第二条命令另外读取本机固定的参考资源包和地图数据，验证数值头、偏移及地图坐标。

指定原生客户端已装入这三帧。隔离试装验证了重复安装和完整回滚，实际安装仅追加这一条包内资源。[安装清单](seal25-overlay-v1/manifest.json) · [实际安装回执](installation-receipt.json)
