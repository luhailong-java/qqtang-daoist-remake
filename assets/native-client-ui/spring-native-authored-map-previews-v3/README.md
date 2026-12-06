# 原生房间选图缩略图第三批

本批增加 122 张房间选图缩略图，覆盖选图目录中 126 个可用条目和 9 个玩法组。地图按源布局组合 190 个已接入的原创站立图元。缩略图以原生尺寸展示玩法分区、通道和场景障碍。

[预览 1](contact-1.png) · [预览 2](contact-2.png) · [预览 3](contact-3.png) · [预览 4](contact-4.png) · [预览 5](contact-5.png) · [预览 6](contact-6.png)

每条缩略图路径按参考客户端的选图目录匹配对应地图，并通过指定客户端中的原图和原地图 SHA-256 复验。导出的 DIMG 逐条保留原有帧头和帧尺寸，校验不透明 RGB565 像素的编码读回。收据与源布局清单记录所用的站立图元、地图和已存在的选图资源。 [安装清单](manifest.json) · [源布局与排除项](source-geometry.json) · [原生格式与资源校验](source-contract.json)

缩略图采用第二批的 40 像素格排布规则，并按原图尺寸等比缩放。缩略图在房间选图窗口的最终显示待实机验收。 [地图锚点实证记录](../../../docs/MAP_ANCHOR_EVIDENCE_20261028.md)

从仓库根目录运行以下命令可重建并逐字节核对提交内的缩略图和预览页。

```powershell
python -B assets/native-client-ui/spring-native-authored-map-previews-v3/prepare.py --check
```

`--verify-source` 复验固定参考包、选图目录、已存在的资源和站立资源安装收据。安装前可附加 `--verify-client <客户端目录>`，逐条验证 122 张原生缩略图及对应的地图文件。

122 张缩略图已装入同一指定客户端，原生路径、文件哈希和逐帧像素已读回。 [安装回执](installation-receipt.json)
