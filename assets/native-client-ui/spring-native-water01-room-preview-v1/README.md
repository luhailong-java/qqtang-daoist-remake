# 水面 01 原生房间缩略图

[水面 01](decoded/water01_4.png)用于原生房间的水面地图选图。14 个已安装的原创站立图元按 `water01_4.map` 的实际布置合成。在原生尺寸下可辨识水面轮廓、通路、石块与障碍。[逐图源文件及布局](source-geometry.json)

`map/water01_4.img` 有固定的 `0x11000000` RGB565+A5 帧标记。导出保留 150×125 尺寸、68 字节头、版本、帧偏移与完全不透明的显示方式。14 个站立位置从指定客户端实际解包，逐像素与试装清单的 PNG 对照一致。[站立帧读回](standing-live-readback.json) · [源合同](source-contract.json) · [原生安装清单](manifest.json)

运行 `python -B assets/native-client-ui/spring-native-water01-room-preview-v1/prepare.py --check --verify-source --fixture` 可复验固定目录、原图组合、原生编解码、隔离安装和恢复。隔离夹具中地图、选择目录和不可执行占位文件保持相同。实机选图窗口观感待验收。[隔离验收](fixture-receipt.json)
