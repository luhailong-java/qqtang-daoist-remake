# 灵葫春灯 12 像素字库

原生客户端 `res/GBK12.bmp` 的离线审看候选。候选采用 2304×1548 黑白双色位图，每格 12×12 像素，单字节前进 6 像素，双字节前进 12 像素。BMP 扫描行自底向上，每字节的高位在左。固定客户端的图形库在字形上传阶段将白像素映射为白色、黑像素映射为透明值。最终混合效果及游戏内可读性待实机验收。

- [GBK12.bmp](GBK12.bmp) 是候选运行时位图。21,967 个已映射码位含两个空格，21,965 个字形有像素，覆盖可印刷 ASCII、单字节欧元符号、GBK 和已解析的 80 个扩展码位。
- [review.png](review.png) 展示 1× 实际像素和 3× 最近邻放大。3× 栏用 42 像素行距，示例包含房间、队伍、准备、连接、地图与结算用语。
- [manifest.json](manifest.json) 记录字形数量、审看文本的码位、构建工具版本及输入输出哈希。[source-layout.json](source-layout.json) 记录固定客户端的布局与码位证据。

字形取自 Noto Sans CJK SC Regular Sans2.004，并按 12 像素重新栅格化。`≒` 和缺字框由本项目绘制。20 个语义待确认的私用码位使用新缺字框。构建仅使用原位图的结构与映射证据，原字形像素未进入候选。原版 OTF 由上游分发。

原字库版权 © 2014-2021 Adobe (http://www.adobe.com/)。本候选字库沿用 SIL Open Font License 1.1，随附完整许可。[上游 Sans2.004](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004) · [源字库](https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf) · [SIL OFL 1.1](OFL-Noto-Sans-CJK.txt)

使用 Pillow 13.0.0 和 FreeType 2.14.3 从仓库根目录复验。命令核对构建输入哈希，重新生成输出并逐字节比较。

```powershell
python -B assets/native-client-ui/spring-gbk12-font-v1/prepare.py --font .artifacts/online-art-20261206/noto-sans-cjk-sc/NotoSansCJKsc-Regular.otf --check
```

候选尚未安装到原生客户端。登录、房间、对局结算和玩家昵称仍待实机验收。
