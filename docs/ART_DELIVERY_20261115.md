# 原生客户端美术接续

2026-11-15（America/New_York）。你提供的 `runtime/client-patched` 目录现已安装 **1,543 件自有图形、2,609 个非空位置**，比上批增加58件PVE地图和3件聊天符号。已全量读取实际文件、解码并核对清单。**所有UI、整款美术和手游美术仍未完成**，目前不能说从该目录启动后看到的全部都是我们的UI。[实际回读](native-client-installation-20261115.json) · [机器进度](ART_PROGRESS_20261115.json)

| 已安装组 | 原生资源 | 非空位置 |
|---|---:|---:|
| UI（含3件新表情） | 840 | 1,593 |
| 物品库存 | 583 | 602 |
| 五件头饰 stand／walk | 10 | 240 |
| 已选地图元素 | 110 | 174 |
| 合计 | 1,543 | 2,609 |

地图另完成70件PVE单帧的原生转换，共213份绘画来源证据通过哈希核验。完整四倍注册帧整体降采样，原帧尺寸、偏移、地图对象偏移、足迹和gridAttr保留；70件编码后的Alpha类别及Alpha≥8包络相符。与旧120件合计190件／294位候选，默认安装110件／174位。[PVE来源与候选](../assets/native-client-maps/pve-v1/README.md) · [合并清单](../assets/native-client-maps/selected-v1/manifest.json)

本轮发现18217–18228共12件源砖块被候选分类器误分成青蓝石地，已排除安装，问题为`source-brick-object-classified-as-blue-slate-ground`。此前68件Alpha警告候选也继续排除。65件PVE候选各有三条待验警告，编号详见PVE清单；其中53件在本次安装子集内。这些警告没有数值通过阈值，未改记为通过：

- `source-region-classification-not-visually-accepted`
- `original-alpha-resolution-resampled-not-native-HD-contour`
- `texture-joins-not-yet-verified`

聊天符号105足球、111玫瑰和120信封使用现有原创绘画，三件均从真实母图重建核对，48份来源及中介证据通过哈希核验。保留原尺寸、偏移、模式、顺序和全部非像素字节，使用自有Alpha；玫瑰完整旋转45度后等比缩入10×19，细叶在1倍下较弱，视觉仍待确认。本次未调用图像模型，历史模型／质量记录原样保留。[浅深底预览](../assets/native-client-ui/emotion-symbols-v1/contact-native-light-dark.png) · [39项逐编号核对](NATIVE_EMOTION_SYMBOL_REUSE_20261115.md)

统一包保留原object.pkg完整前缀，882条包内索引指向自有图形，另2,600条不变；替换661个松散图像，总663个实际文件可恢复。副本完成安装、重复安装、两次全解码回读及全文件恢复；真实目录随后升级并全量回读。Client.exe与固定样本相同，UI文字／颜色组合数据未被图片安装覆盖。[副本事务](native-ui-install-fixture-20261115.json) · [统一包及恢复](../assets/native-client-bundle/review-v1/README.md)

Node89项与图像格式19项检查通过，新转换器／地图合并／统一包重放一致，预览HTTP的2,467个文件SHA与清单相符，PNG和GIF类型正确；构建通过。原客户端没有启动，没有GUI代审；以上不等于运行、时序、挂点或用户视觉验收。[HTTP回读](native-art-http-check-20261115.json)

UI图像分母仍为4,210路径，本次UI／库存实际覆盖1,423，余 **2,787**：165个聊天表情／589个原位置，以及2,622个库存图像路径。地图没有计入UI分母。2,361个源物品ID仍缺自有候选，3767原生库存绑定待证；人物七层完整动作、其余装扮、地图全态、怪物、特效、原生音频及动态界面内容继续待补。[逐路径差额](NATIVE_UI_REMAINING_20261115.md)

参照继续为用户提供的固定社区QQTang-Local样本，来源、身份和原版下载线索保留在[QQ堂参照MD](QQTANG_REFERENCE_SOURCE.md)。高清母图与逻辑几何继续留作手游制作，本次PC安装不代表手游完成。此前仅8张指定静态修复图获人工批准，该批准不扩展到本批。
