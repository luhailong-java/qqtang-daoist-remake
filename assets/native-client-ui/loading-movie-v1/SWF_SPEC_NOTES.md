# Loading.swf：规范出处与边界

依据是 **Adobe Systems Incorporated《SWF File Format Specification Version 19》(2012)**，而非第三方播放器的行为猜测。[Adobe 原文 PDF 镜像](https://open-flash.github.io/mirrors/swf-spec-19.pdf)保留出版与版权页；2026-11-29 访问旧 Adobe 官方 PDF 地址返回 404。此处只链接规范，不把整本手册复制进项目。

- [头、压缩、RECT 与帧率：PDF 第27–28页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=27)：CWS 在8字节头之后使用zlib，FileLength是解压总长；RECT单位twips，20twips等于1像素。UI16帧率是8.8定点数。本源因此为400×350、1536/256=6fps、15帧，名义周期2.5秒，非实速测量。
- [MATRIX/CXFORM：PDF 第22–26页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=22)：缩放旋转项为16.16、平移为twips；色变乘数以256表示1。新葫芦轻摆与玉点透明度均用这些原生字段。
- [放置与事件：PDF 第38–39页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=38)：26是PlaceObject2，ClipActions有单独flag。34份源载荷全部消耗，flag分布6×6、14×2、9×13、3×13；未见clip动作、名称、ratio或clipDepth。
- [形状：PDF 第120–134页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=120)：2/22/32分别定义Shape/Shape2/Shape3；9是背景色、1是提交一帧、0是结束。源只含这7类tag，共71条、20个shape、15帧，无尾部残留。
- [动作：PDF 第64–119页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=64)：DoAction(12)、DoInitAction(59)、DoABC(82)、按钮动作和嵌套精灵不在本源；也没有导入、导出符号或外部媒体tag。此结论仅适用固定SHA的这个文件，不批准其他SWF，更不推断QBV为视频。
- [透明位图：PDF 第143–144页](https://open-flash.github.io/mirrors/swf-spec-19.pdf#page=143)：DefineBitsLossless2(36)自SWF3支持RGBA透明度；格式5是行优先、预乘RGB的ARGB数据，再作zlib压缩。新候选采用此SWF6可用表示；预乘有整数舍入，不冒称原始透明RGB逐字节不变。

源诊断图只作 **reference-only**：二次曲线采样、Pillow奇偶填充和近似渐变，未执行Flash；抗锯齿、线帽及播放器渐变逐像素一致性未证明。15帧均已静态查看，旧画面是字标与分段加载条。

文件内部没有观察到脚本或外部资源依赖，能够独立解释其视觉时间轴。ActiveX/宿主仍可能在文件外控制播放、停止、尺寸或生命周期；这些调用点、真实速度、最终循环及原客户端显示没有运行验证。新候选是自有视觉数据，不是Flash动作API或运行兼容性的全面证明。
