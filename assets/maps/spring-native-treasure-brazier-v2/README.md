# 宝藏地图铜石火盆 10006

五种独立火冠与一套铜盆、熔石底座组合成原生常驻动画。火冠依次左倾、展开双焰、向上分叉、升高并冒火星、收回低焰。这个图元出现在 13 张地图文件中，对应 14 个房间目录条目。页面下方为原生 1× 图，上方按 3× 放大显示逐帧轮廓。[原生拼图](native-contact.png) · [地图与源窗口](source-geometry.json)

原生五帧均保留宽 40 像素、各自的高度、带符号偏移与顺序。读回后 A8 和 A32 的轮廓外框逐帧完全一致，非透明面积相对源样本最大分别减少 8.88% 和 11.70%。共用坐标的石座区域逐像素一致。[逐帧读回数据](render-evidence.json)

透明母版使用 OpenAI API Key 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst` 和 `max` 画质生成，使用项目已有的两张铜石火盆原画作参考。窗口依据为图像编号 10006 的源包头与透明度统计。[透明母版](master.png) · [生成回执](master.png.generation.json) · [提示词](prompt-v1.txt) · [参考原画](../treasure/pieces/10006-treasure-v1.png) · [第二张参考原画](../treasure/animation-candidates/10006/frames-compatible-x4/frame-002.png)

`python -B assets/maps/spring-native-treasure-brazier-v2/prepare.py --check` 逐字节复验导出的原生图、逐帧 PNG 和记录。本机有固定参考包时加 `--verify-source` 可复核源路径、帧头与透明度统计。原生实速观感由用户在客户端验收。

已装入指定原生客户端并逐帧读回五帧。隔离安装验证了原生路径和精确恢复。 [安装回执](installation-receipt.json)
