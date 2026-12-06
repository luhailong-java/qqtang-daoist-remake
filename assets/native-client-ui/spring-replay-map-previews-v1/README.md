# 春节房间地图缩略图

三张原创示意画分别突出沙漠石径与红鼓、青石包子市集、绿茵练习场和葫芦糖泡。缩小至原生 150 × 125 后仍能从构图和色块区分三类地图。画面供房间选图识别，烘焙文字和控件均为空。 [原生尺寸对照](contact.png)

| 房间选图 ID | 回放对应 | 客户端路径 | 交付成图 |
| --- | --- | --- | --- |
| 311、315 | 教程一，沙漠 | `map/desert11_8.img` | [解码预览](decoded/desert11_8.png) · [原生 DIMG](patch/map/desert11_8.img) |
| 806 | 教程二，抢包子 | `map/bun06_8.img` | [解码预览](decoded/bun06_8.png) · [原生 DIMG](patch/map/bun06_8.img) |
| 704 | 教程三，踢炸弹 | `map/bomb04_8.img` | [解码预览](decoded/bomb04_8.png) · [原生 DIMG](patch/map/bomb04_8.img) |

固定 QQTang-Local 样本的 `map/mapDesc.py` 将这三条松散资源登记为可选地图的 `previewFileName`。压缩包的资源索引没有同名条目。三份 DIMG 逐字节保留原生 68 字节文件头，维持一帧、原偏移、原像素格式和 56,318 字节长度。导出为全不透明，复验了 RGB565 量化边界。对应地图文件和三份原生回放不在补丁清单中。 [源合同](source-contract.json) · [安装清单](manifest.json) · [回放取证](../../../docs/SPRING_FESTIVAL_NATIVE_TUTORIAL_AND_SEAL_20261206.md)

隔离夹具通过预检、安装、重复安装及字节级恢复。三个同名地图和不可执行的客户端占位文件也通过哈希比对。夹具不启动客户端。 [夹具回执](fixture-receipt.json)

三张图已装入指定 QQTang-Local 客户端，重复安装确认状态正确。原生读取逐张比对编码、尺寸及透明度，安装前后同名地图、三份回放和客户端程序的 SHA-256 一致。本次联合读回 4,657 个图形资源和 7,088 个非空帧位。房间界面实际显示待实机验收。 [客户端回执](installation-receipt.json)

在仓库根目录使用配有 Pillow 13.0 的 Python 执行 `python -B assets/native-client-ui/spring-replay-map-previews-v1/prepare.py --check --fixture --verified-on 2026-12-06` 可重建对照。 [逐图实际参考和来源记录](REFERENCE_IMAGES.md)
