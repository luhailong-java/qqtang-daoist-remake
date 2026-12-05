# 团子灯灵败退

团子灯灵在最后一击后歪身一晃，再收低身形，闭眼落地，最后灯芯与灯壳转暗。四帧延续道家 Q 版春节站姿里的青玉冠珠、朱砂绢壳、软团短足和描金祥云。

| 单帧 | 画面 | 预览停留 |
| --- | --- | --- |
| [defeat-01.png](defeat-01.png) | 歪身摇晃，抬起一只短足 | 85 毫秒 |
| [defeat-02.png](defeat-02.png) | 半睁眼回缩，两足贴地 | 110 毫秒 |
| [defeat-03.png](defeat-03.png) | 合眼落地，双足朝前 | 155 毫秒 |
| [defeat-04.png](defeat-04.png) | 灯芯暗伏，轮廓完整 | 275 毫秒 |

四个独立文件均为 384 × 384 RGBA，[四格图集](defeat-atlas.png)为 768 × 768 RGBA，按行从左到右切以还原单帧。沿用团子灯灵站姿、步行和受击脚底锚点，左上原点坐标是 (192, 361)，底边为排他边界，左下原点归一化坐标为 (0.5, 23/384)。[对照图](defeat-contact.png)附 122 和 64 像素大小的站姿及四相；[动图](defeat-preview.apng)原尺寸播放一次，时长 625 毫秒。

适用探险中 `monster-defeated` 且 `boss=false` 的普通团子灯灵。接入时可在旧位置单次播放，播毕撤下败退层。时长用于离线预览，正式呈现由接入确定。

在项目根目录使用含 Pillow 的 Python 运行 `python -B assets/creatures/spring-festival-normal-defeat-v1/prepare.py --check`，可复验透明度、脚底线、图集回切和 APNG 像素及时长。[逐图参考记录](REFERENCE_IMAGES.md) · [清单](manifest.json)。已做离线画面检查，待用户目验。
