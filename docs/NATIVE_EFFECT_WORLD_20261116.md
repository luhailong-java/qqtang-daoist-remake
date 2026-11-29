# 原生特效序列候选转换

2026-11-16。审查16组现有特效，实际导出7份原生资源／36个原位置；9组继续待补。所有画稿、母图、来源哈希和完整帧注册逐项核对，没有新增模型调用，没有安装用户客户端或修改统一包。

[机器记录](NATIVE_EFFECT_WORLD_20261116.json) · [原生清单](../assets/native-client-effects/world-v1/manifest.json) · [浅深底预览](../assets/native-client-effects/world-v1/contact-native-light-dark.png)

flame1–9旧稿的operation为`generated-material-interior-RGB-resample-plus-original-frame-alpha`，明确使用原Alpha蒙皮，全部排除原生导出，须重绘完整自有Alpha。这不是缺少技术编码器；不能用包内原图轮廓冒充完整自有特效。

成功项从真实生成母图按记录的裁片／等比缩放操作重建像素，逐字节核对既有RGBA帧，再对完整注册四倍帧整体降采样。原路径来自已记录的packagePath与原始资源SHA，未按数字推测路径。保留原帧顺序、尺寸、原偏移、模式、重复类与非像素字节，不以静态图填充缺帧，未知原时间保持null。

原记录仍保留以下待验限制，没有数值通过阈值：

- `alpha halo and source-relative scale not accepted`
- `source frame offsets retained verbatim; renderer origin/sign not verified`
- `breathing loop requires real playback and target-background review`
- `shared-root projection, effect usage and timing unverified`
- `actual background, decay readability and neighboring-cell overlap need playback review`

现有候选的数值警告仍未解决：
- `visible-proportions-differ-more-than-10-percent`：`object/magic/magic0013.img` 原位置6，值0.19842129701284628，阈值0.1，画稿`assets/effects/states/cloudburst-explosion/06.png`。

magic3／13／40／41的资源名与eff组合关联含数字名对应推断，原渲染器查找、混合、层级与时间尚未核实；两弧仅是救援的两个资源部分，不能称整套救援完成。magic13旧v2母图以及救援两弧的请求留白未全部达到，Alpha≥8格边清楚也不将留白或组合改记通过。

完整特效、原时序、运行、手游与用户画面验收继续待证。重放使用带Pillow的Python执行 `python -B scripts/build-native-effect-art.py --check`；该模式不写文件。
