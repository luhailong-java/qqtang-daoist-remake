# 三种雪偶的原生触发闪色

2004、2005、2011 各有独立的两帧触发资源。固定源包中三套触发的第 0 帧均与各自站立帧的 RGBA 完全相等，第 1 帧只改变 20 个眼部像素，透明通道和站位不变。

沿用已登记的三张原创雪偶站立图，在各自眼睛绘制淡青冰光。原尺寸第 0 帧与原创站立图逐像素相等，第二帧的变化保留在原画两只眼内。六帧均通过 DIMG 读回、源窗和透明轮廓检查。预览同时展示原尺寸和放大五倍的眼部。实速和亮色观感由用户在客户端验收。

可运行 `python -B assets/maps/spring-native-snow-figure-trigger-v1/prepare.py --check`，具有固定原始包时可加 `--verify-source`。

[原尺寸和眼部放大图](native-contact.png) · [逐帧回读](render-evidence.json) · [源路径与原创站立帧](source-geometry.json)

三条触发资源已装入指定原生客户端并逐帧读回，共六个位置。 [安装回执](installation-receipt.json)
