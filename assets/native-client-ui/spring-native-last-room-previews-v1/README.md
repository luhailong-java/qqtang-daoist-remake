# 黄金甲城与水寨原生选图预览

这三张房间预览使用已接入的 32 个原创图元，按本项目留存的地图坐标、占地和帧偏移合成。空地形格由大地面、檐廊和水岸图元覆盖。每张 600×520 合成图逐像素核对为全不透明，再等比缩放至各自的选择器帧窗。 [缩览检查](contact-1.png)

| 预览图 | 实际原生路径与选图入口 | 原生尺寸 |
| --- | --- | ---: |
| [黄金甲外城](decoded/town16_8.png) | `map/town16_8.img` · 217 与道具场 219 | 150×137 |
| [黄金甲内城](decoded/town17_8.png) | `map/town17_8.img` · 218 与道具场 220 | 150×131 |
| [水面17 水寨](decoded/water16_8.png) | `map/water16_8.img` · 17 | 152×126 |

原生选择器注册通过固定 `mapDesc.py` 的数据记录核对。三张图均保留 68 字节帧头、零偏移和 RGB565+A5 编码。指定客户端中的三个源地图、选图目录和 32 个已装原创图元均完成读回核对。 [源地图和图元记录](source-geometry.json) · [安装清单](manifest.json) · [隔离试装、重装与恢复回执](fixture-receipt.json)

运行 `python -B assets/native-client-ui/spring-native-last-room-previews-v1/prepare.py --verify-source --check --fixture` 可复验全部三张产物。正式客户端的选图窗口观感和交互待实机验收。
