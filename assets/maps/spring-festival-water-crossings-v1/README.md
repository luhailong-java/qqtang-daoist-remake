# 春节水岸荷叶踏面

玉绿荷叶、金色叶脉和小朱绳结为水岸增加一组低矮的通行提示。四个状态保留同一水面中心，踏动时水纹扩开，荷叶退没后只余散纹。

| 素材 | 用途 |
| --- | --- |
| `lotus-crossing-stable.png` | 叶面浮稳，金边与叶脉完整 |
| `lotus-crossing-stepped.png` | 踏动，完整叶面外有低溅水纹 |
| `lotus-crossing-sinking.png` | 退没，仅剩贴水的部分叶面 |
| `lotus-crossing-ripples.png` | 叶面退去后的散纹 |

四图各为 256 × 256 RGBA，占一格，水面锚点为画布左上起算的 `(128,128)`，归一化为 `(0.5,0.5)`。512 × 512 图集从左到右、从上到下读取。切片、母图坐标及输出哈希见清单。通行条件与正式状态节拍由客户端接入时指定。

离线检查核对了原图和输入图哈希、透明边、图集逐像素复拼、相邻状态在 40 像素水面上的区分，以及 APNG 的四个预览时长。用 Python 和 Pillow 13.0.0 在项目根目录运行 `python -B assets/maps/spring-festival-water-crossings-v1/prepare.py --check` 可复验。画面待用户目验。

[水面比例预览](water-crossings-preview.png) · [状态顺序预览](water-crossing-preview.apng) · [图集与切片坐标](manifest.json) · [逐图参考](REFERENCE_IMAGES.md)
