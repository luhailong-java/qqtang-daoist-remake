# 原生对局开场动效

原生开场的「准备」和「开战」分别换用青玉、朱漆标题牌，共用绘制的金云扫光。三个图像各一个原生帧，交由现有 `ready.eff` 的四段轨道显示。客户端内有该效果路径，归档效果逐段注明 135、136、137 的资源编号与名称。输出保留三条图像路径、各自尺寸和带符号注册点。[1× 与 0.5× 预览](native-contact.png) · [源路径与轨道证据](source-geometry.json)

在原生编码读回中，A8 轮廓完全一致，A32 的轮廓边最大相差 1 像素。可见面积相对源样本分别最多相差 3.01% 和 3.86%。Noto Sans SC 的粗体字形已单独以无损蒙版保存，便于离线重放。动态轨道和原生实速的实际观感待客户端验收。[读回报告](render-evidence.json) · [字形依据](lettering.json)

透明图集使用 OpenAI API Key 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst` 与 `max` 画质生成，实际传入两张项目原创界面画稿。`python -B assets/native-client-effects/spring-native-battle-countdown-v1/prepare.py --check` 逐字节复验输出，本机具备固定源包时可加 `--verify-source`。[透明图集](master.png) · [生成回执](master.png.generation.json) · [提示词](prompt-v1.txt) · [青玉界面参考](../../ui/jade-parchment-v1/jade-title.png) · [卷轴动效参考](../../ui/spring-wave-banner-motion-v1/03-settled.png)

三个开场资源已装入指定原生客户端并逐项读回。隔离安装完成重复装入与精确恢复。 [安装回执](installation-receipt.json)
