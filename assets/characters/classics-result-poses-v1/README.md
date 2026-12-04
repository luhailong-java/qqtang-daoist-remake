# 春节角色胜负姿态

关羽、林冲、孙悟空和赵云各有正面胜利、落败两张关键姿态。胜利由抬手致意过渡至收势，落败由失意沉肩过渡至安静低头。沿用本项目经典人物的道家 Q 版造型、对战正面视角与各自的兵器。

## 导出

| 文件 | 尺寸和内容 |
| --- | --- |
| `<角色>/master-v1.png` | 图像工具原始透明母图，保留原始尺寸与字节 |
| `<角色>/victory-{01,02}.png` | 256 × 256 RGBA，胜利起势、收势 |
| `<角色>/defeat-{01,02}.png` | 256 × 256 RGBA，落败起势、收势 |
| `<角色>/result-2x2.png` | 512 × 512 RGBA，原尺寸切片紧邻拼接，左上和右上为胜利，左下和右下为落败 |
| `manifest.json` | 文件与哈希、源格坐标、成图切片坐标及锚点 |

四张单图从左上计量共用脚底锚点 `(128,224)`，从左下计量的归一化坐标为 `(0.5,0.125)`。四格图的四个切片原点从左上依次为 `(0,0)`、`(256,0)`、`(0,256)`、`(256,256)`。透明边留在各自的 256 × 256 切片中。

## 预览与参考图

- [胜负总览](result-poses.png) · [胜利两姿态预览](victory-preview.gif) · [落败两姿态预览](defeat-preview.gif)
- [关羽](guan-yu/REFERENCE_IMAGES.md) · [林冲](lin-chong/REFERENCE_IMAGES.md) · [孙悟空](sun-wukong/REFERENCE_IMAGES.md) · [赵云](zhao-yun/REFERENCE_IMAGES.md) · [总览与动图输入](PREVIEW_INPUTS.md)

两张动图用于看清姿态差异，帧停留 260 和 720 毫秒。过渡帧与正式播放时序待制作，当前图仍待目验。在项目根目录使用已安装 Pillow 的 Python 运行 `python -B assets/characters/classics-result-poses-v1/prepare.py --check`，可以从母图和配准数据重建并逐字节比较单图、四格图、总览和动图。
