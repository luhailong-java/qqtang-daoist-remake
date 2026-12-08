# 四款商城糖泡的独立对局循环

四件糖泡沿用各自的原创商城设计。母图保留实际传入的库存画和用于轮廓、层次与游戏尺度的世界糖泡参考。

| 商城物品 | 母图和实际参考 | 原生尺寸回读 |
| --- | --- | --- |
| 4572 金蜜玉壶，蜂影四相 | [母图](4572/master.png) · [生图记录](4572/master.png.generation.json) | [8 个帧位](4572/native-contact.png) |
| 4600 玉瓷云骨泡，眼光与压缩循环 | [母图](4600/master.png) · [生图记录](4600/master.png.generation.json) | [4 个帧位](4600/native-contact.png) |
| 4655 金麦雀巢，巢口探头及呼吸循环 | [母图](4655/master.png) · [生图记录](4655/master.png.generation.json) | [15 个帧位](4655/native-contact.png) |
| 4719 红绫锤童，发冠、探眼、抬锤 | [母图](4719/master.png) · [生图记录](4719/master.png.generation.json) | [12 个声明帧与 4 个尾部帧](4719/native-contact.png) |

两个标准图像文件和两个非标准图像文件均保留原始画布、帧偏移、尺寸、BGRA8 像素模式及准确的帧复用。非标准文件的长度、DIMG 文件头和每个完整帧头保持原字节，尾部的四个完整图像与三段已定位的 BGRA 切片均由原创图重建。4719 有一段与尾部扬锤帧对齐的部分图像，以连续 344 个相同像素及相同末尾确定位置，用该扬锤帧的新像素填满同一字节区间。原生引擎何时读取声明数之外的图像待实机确认。 [标准批清单](overlay/manifest.json) · [尾部像素及帧证据](legacy-overlay/render-evidence.json)

两个批次皆在隔离副本完成导出、安装、重复安装及逐字节还原复验。实机倒计时、靠近障碍的图层及起爆衔接待验收。 [标准试装回执](overlay/fixture-receipt.json) · [非标准试装回执](legacy-overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 可复验。

```powershell
python -B assets/native-client-world/spring-native-extended-bubbles-v1/prepare.py --check
python -B assets/native-client-world/spring-native-extended-bubbles-v1/prepare.py --legacy --check
```
