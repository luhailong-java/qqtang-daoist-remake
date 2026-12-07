# 无敌闪光

`Client.exe` 直接引用 `effect/flash2.eff`。固定源包中的 `effect/wudi2.eff` 与其字节一致，两条路径都调用 `object/magic/magic0139.img` 的 15 帧，帧间隔 100 ms，总时长 1,500 ms。15 帧分别安排微光的沿边移动和亮灭，薄壳透出角色及地面。 [深浅地面预览](native-contact.png) · [原生资源](magic0139.img) · [逐帧 PNG 与轨道证据](render-evidence.json)

母素材来自项目已有原创成图。使用保护泡第三帧的壳面，将玉色调整为浅金白，把天降泡泡接地提示中的三个小光点提取为独立粒子，逐帧改变它们的大小、位置和透明度。所用裁窗、色彩增益、原图和源回执哈希可在逐帧证据中核对。 [保护泡壳面](../../effects/states/protection-bubble/03.png) · [落地提示光点](../../effects/spring-sky-bubble-landing-v1/01-cue.png) · [源图裁切与配色](render-evidence.json)

隔离安装复验通过。15 个不同画面的 DIMG 非像素字节、原生尺寸、带符号挂点和 A8、A32 两级透明覆盖完全一致。实机中的角色穿插与闪光播放待确认。 [隔离安装回执](invincibility-flash-fixture-v1/fixture-receipt.json)

从项目根目录运行 `python -B assets/native-client-effects/spring-native-invincibility-flash-v1/prepare.py --fixture --check` 可复验。
