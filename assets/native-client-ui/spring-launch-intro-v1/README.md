# 春节原生启动影片

`QQT2.wmv` 是《灵葫大作战》的原创启动影片候选。镜头从梅门石径进入灯市，最后抵达云纹葫芦坛，由项目字标收尾。三张原创场景母图均由本机 OpenAI 图像 API 使用 `gpt-image-2.6-sunburst` 和 `max` 生成。实际使用槽位 1（`sk-proj-...crkA`），各张 PNG 旁保留提示词及回执。 [三镜头和标题定帧](contact.png) · [短版审看预览](preview.apng) · [成片 WMV](QQT2.wmv)

每张母图都传入项目的春节启动底图和春灯道场地面。前者约束石栏、瓦屋与云山关系，后者约束浅玉、象牙色、朱砂和哑金配色。终帧叠用项目正式字标，场景和字号保持独立。 [春节启动底图](../../ui/spring-festival-entry-controls-v1/startup/startup-4x3.png) · [春灯道场参考](../../ui/spring-festival-v1/arena/master-v1.png) · [项目字标](../../branding/linghu-wordmark-v1.png)

| 镜头 | 原创母图 | API 回执 | 成片取样 |
| --- | --- | --- | --- |
| 梅门石径 | [母图](01-peach-pass-master.png) | [回执](01-peach-pass-master.png.generation.json) | [定帧](01-peach-pass.png) |
| 春日灯市 | [母图](02-plum-market-master.png) | [回执](02-plum-market-master.png.generation.json) | [定帧](02-plum-market.png) |
| 云纹葫芦坛 | [母图](03-gourd-shrine-master.png) | [回执](03-gourd-shrine-master.png.generation.json) | [定帧](03-gourd-shrine.png) |
| 字标收尾 | [沿用葫芦坛](03-gourd-shrine-master.png) | [字标来源](../../branding/linghu-wordmark-v1.png) | [定帧](04-wordmark.png) |

本地固定源的可查规格为 ASF、WMV2、640 × 480、24 fps、约 66.79 秒，音轨为 44.1 kHz 双声道 WMA2。成片解码 1603 帧及新建静音流，ASF 声明播放长度 66.838 秒。已用 Windows 文件属性核对 24 fps 声明和显示尺寸。固定源只用于读取容器和显示属性，构建输入为上述自有画稿。 [源规格与哈希](source-envelope.json) · [候选编码和独立解码证据](encoding-receipt.json) · [文件清单](manifest.json)

在仓库根目录运行以下命令，可重放 4 张定帧和短版 APNG，并核对完整 ASF 字节、音视频流和时长。需要重编码时移除 `--check`，再用 `--ffmpeg` 指定 FFmpeg 7.1 可执行文件。加上 `--ffmpeg` 也能在复验时重新解完整 WMV。原生宿主播放待验。 [编码工具的固定 Windows wheel](https://pypi.org/project/imageio-ffmpeg/0.6.0/) · [ASF 容器结构](https://learn.microsoft.com/en-us/windows/desktop/medfound/asf-file-structure)

```sh
python -B assets/native-client-ui/spring-launch-intro-v1/prepare.py --check
```

## 安装与恢复

2026-12-06 已安装进用户的 `QQTang-Local/runtime/client-patched/QQT2.wmv`，静态回读与仓内成片完全一致。原片和回执保存在项目忽略的备份目录。原生播放待目验。 [安装回执](../../../docs/native-spring-intro-installation-20261206.json)

`python -B assets/native-client-ui/spring-launch-intro-v1/install.py --client-root <QQTang-Local/runtime/client-patched>` 默认只核对文件。加 `--apply` 安装，加 `--restore` 恢复经哈希核对的原片。已在隔离目录复验安装、重复安装和恢复。
