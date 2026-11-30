# 林冲资料头像逐图参考

成图 `E:/work/qqtang-daoist-remake/assets/characters/classics-profile-v1/lin-chong/portrait.png` 取自内置 `image_gen.imagegen` 实际返回的透明母图 `E:/work/qqtang-daoist-remake/assets/characters/classics-profile-v1/lin-chong/master-v1.png`。两张参考均先实际打开，再按表中顺序附给生成工具。 [实际提交](submission-v1.json) · [提示词](prompt-v1.txt) · [生成记录](master-v1.png.generation.json)

| 实际图像输入 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-masters-v1/lin-chong/master-rgba.png` | 现有林冲身份母图，用于保留上挑浓眉、短髯、乌冠云扣、青灰袍和标志性的红缨枪。 |
| `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/preview-three-heroes-v1.png` | 已获确认的三人预览，用于核对中间林冲的道家 Q 版比例和神态。 |

单人头肩构图沿用既有身份。枪尖和红缨位于头像左侧，脸部没有遮挡。运行图为 512×512 RGBA，经低透明杂点清理、等比缩放、透明画布居中。32、64、96、120 像素的深浅底预览均由本页成图派生，用于检查辨识度。 [深浅底预览](preview.png) · [尺寸、实际参考与哈希](manifest.json)

使用 `python -B assets/characters/classics-profile-v1/lin-chong/prepare.py --verify` 复核生成证据和派生文件字节。
