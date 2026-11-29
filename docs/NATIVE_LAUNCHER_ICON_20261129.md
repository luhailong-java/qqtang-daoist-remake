# 独立玉葫芦图标候选

固定社区样本的`icon/jade.ico`含一个64×64、32bit DIB子图，16958字节。此批沿用本项目《灵葫大作战》字标的玉葫芦／太极身份重新绘制1254×1254透明母图，输出自己的64×64图标；原62字节头、尺寸、位深、顺序和总长度保留，BGRA颜色与AND透明mask均来自自有像素。

完整母图整画布经预乘透明LANCZOS缩放，不抠旧Alpha、不键色、不裁A8内容框。32／16是从64输出派生的诊断PNG，未给ICO增加其他子图，也未把诊断当作系统或手游运行证据。原母图上下留白小于提示的12%，轴向略向画面左倾，均明确记录；原生A8范围[10,5,52,59]在64画布内，实际明暗底查看没有确认裁切或底板问题。

实际使用内置imagegen，一次成功返回；实际模型和质量未披露。原生结构的8项正反例、源ICO往返原字节、Pillow与独立struct像素回读、导出只读重放通过。此图尚待合包安装及用户视觉验收，PE内嵌图标、启动器EXE、字体和启动媒体均未据此标完成。

逐张成图的实际绝对参考路径、用途和诊断拼图全部成员见[参考图清单](../assets/native-client-ui/launcher-icon-v1/REFERENCE_IMAGES.md)与[逐图JSON](../assets/native-client-ui/launcher-icon-v1/reference-inputs.json)。四张实际图像输入为本项目自有字标、用户当前邮件图／组队图的字节快照及源ICO的64解码参考；源图标只负责原槽位与小尺寸用途，不复制旧字标。

[独立回读](NATIVE_LAUNCHER_ICON_READBACK_20261129.json) · [实际原尺寸查看记录](../assets/native-client-ui/launcher-icon-v1/native-contact-review-20261129.json) · [明暗对照](../assets/native-client-ui/launcher-icon-v1/contact-source-own-light-dark.png)

所有操作只读源数据并处理自己的图片，未执行原EXE／DLL／PYC或GUI。新的ICO检查入口限制为精确`icon/jade.ico`路径、源SHA与已知单64头部；其他ICO布局继续拒绝，冻结DIMG/TGA/GIF codec未改。
