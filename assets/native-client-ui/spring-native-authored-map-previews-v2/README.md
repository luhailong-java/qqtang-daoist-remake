# 原生房间选图缩略图

98 张原创房间缩略图覆盖 11 个玩法组和 100 个选图目录条目。图面从原地图布局和 162 个已接入的原创站立图元逐格组合，表现各地图的通道、障碍和主要场景轮廓。

[预览 1](contact-1.png) · [预览 2](contact-2.png) · [预览 3](contact-3.png) · [预览 4](contact-4.png) · [预览 5](contact-5.png)

资源路径依照固定参考包中的 `mapDesc.py` 的 `previewFileName` 核对，并复验指定客户端中同名地图文件的 SHA-256 和原缩略图字节。每张替换图保留原有 68 字节帧头及帧尺寸。自动验收核对不透明 RGB565 像素的编码读回值和松散资源路径。 [安装清单](manifest.json) · [地图布局和源文件](source-geometry.json) · [参考包身份](source-contract.json)

图面按 40 像素格、地图图元偏移和 DIMG 帧偏移排布后等比缩放。实际客户端如何组合两组偏移仍待查证，选图窗口的最终画面待实机验收。 [地图锚点实证记录](../../../docs/MAP_ANCHOR_EVIDENCE_20261028.md)

从仓库根目录运行以下命令，可按清单和记录的源文件重建并核对提交内的全部缩略图。

```powershell
python -B assets/native-client-ui/spring-native-authored-map-previews-v2/prepare.py --check
```

附加 `--verify-source` 可复验固定参考包、选图目录和站立资源安装收据。安装前使用 `--verify-client <客户端目录>` 复验原始松散缩略图和同名地图文件。

98 张房间缩略图均已装入指定客户端的松散资源目录，并核对安装后的文件与逐帧像素。 [安装读回](installation-receipt.json)
