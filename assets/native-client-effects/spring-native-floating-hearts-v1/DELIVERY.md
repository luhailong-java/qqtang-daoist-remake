# 漂浮心意

`Client.exe` 直接引用 `effect/love.eff`。固定轨道用 `object/magic/magic0188.img` 的 9 帧，每帧 120 ms，总时长 1,080 ms。从一颗灯红心起跳，再分出桃粉与浅金小心，到顶端渐隐。保留原挂点 `(-50, -90)`，所有小心按原生位置升高并分散。 [深浅地面预览](native-contact.png) · [原生资源](magic0188.img) · [逐帧 PNG 与轨道证据](render-evidence.json)

从项目原创表情心形母图取三枚完整心形。完整小心分别调整为灯红、桃粉和浅金三色，以原画的金边和高光维持小尺寸辨识度。续接前一颗小心的上升轨迹，为新小心设定前后遮盖和轻微摆动。逐帧记录包含每颗心实际使用的母图裁窗、变换和透明量。 [心形母图](../../native-client-ui/emotion-props-motion-v1/mother-hearts-v1.png) · [母图生成回执](../../native-client-ui/emotion-props-motion-v1/mother-hearts-v1.png.generation.json) · [裁窗及色彩变换](render-evidence.json)

隔离安装复验通过。9 个不同画面的原生容器和带符号挂点保留，A8、A32 的边界和覆盖逐帧完全一致。实机表情触发和多人叠层待确认。 [隔离安装回执](floating-hearts-fixture-v1/fixture-receipt.json)

从项目根目录运行 `python -B assets/native-client-effects/spring-native-floating-hearts-v1/prepare.py --fixture --check` 可复验。
