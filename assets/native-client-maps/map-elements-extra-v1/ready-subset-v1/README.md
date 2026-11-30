# 地图图元候选子集（2026-11-30）

本子集只有14条完整资源、39个非空帧、37个独立RGBA类。保留原DIMG头、尺寸、偏移、方向、帧顺序和全部非像素字节；没有半条序列，没有使用源Alpha蒙皮或按可见轮廓适配。

本批共11张真实builtin返回，包含失败和真实修正版。选用01-v2的24类；旧02的13类按A3上排C024–029六格、A2下排C030–035六格、B2的C036一格精确选择。每格使用同一预先固定完整源框，实际PNG与完整ownership各自保存，未把不同图片拼接成一张所谓新生成母图；未选失败格和原未用格的RGBA一并保留。

选中格逐一通过真实Alpha0、3px跨格边界、固定完整源框外Alpha8=0门禁。`native-independent-readback-20261130.json`重新从原ZIP/index/zlib和原生字节读取14资源/39帧，逐像素核对37类采样及量化、同源别名相等、不同类不坍缩，并重拼所有11张完整母图（含未选/未用格）。`split-repair-admission-selfcheck-20261130.json`在上级目录，13项篡改/缺类/重叠/SHA/源完整框负例均拒绝。

原尺寸明暗接触图2张和大帧完整1x/2x面板10张均已实际打开；这是静态查看，不是GUI代审、原生运行或用户验收。逐成图实际参考绝对路径/用途及拼图全部成员见[REFERENCE_IMAGES.md](REFERENCE_IMAGES.md)，机器记录为`reference-inputs.json`。

沿用保守地图默认资格：整资源每帧的不透明类别与源Alpha8包络需相同。当前14条均有自有形状包络差异，默认安装资格0；本子集未加入客户端或聚合包。其余44页尚待真实图像返回，230条整批、原时序/遮挡/连边/挂点、整款与手游均未完成。源程序未执行。

复现：`python -B scripts/build-native-map-elements-extra.py --export-ready-subset --check`；独立回读需传本`manifest.json`当前SHA，使用`--independent-ready-subset --manifest-sha256 SHA --check`。主窗口统一Git备份、合包、安装和Push，本窗口不操作它们。
