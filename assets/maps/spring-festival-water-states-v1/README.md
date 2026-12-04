# 水岸莲灯石墩

适用于水岸或临水道路的春节障碍。朱砂莲灯、暖金灯芯和玉灰云纹台沿用《灵葫大作战》的道家 Q 版材质。水面家族已有静态图元候选，本组补同一件原创障碍从完好到残迹的状态画面。

| 文件 | 画面 | 轮廓高度 |
| --- | --- | --- |
| `lotus-pier-stone-intact.png` | 完整点亮的莲灯与石台 | 181 px |
| `lotus-pier-stone-cracked.png` | 保持完整体量，灯瓣缺角、石台斜裂 | 181 px |
| `lotus-pier-stone-broken.png` | 灯身倒伏碎落，保留台座 | 117 px |
| `lotus-pier-stone-remnant.png` | 四块贴地残片让出视线 | 29 px |

导出均为真实透明的 256 × 256 RGBA PNG，单格占地建议 `1 × 1`。四图共用地面基准像素 `(128,220)`，坐标原点在画布左上角。使用左下角归一化坐标时为 `(0.5,0.140625)`。前三态共用等比缩放，残片采用独立母图且保持更小的轮廓。状态切换时机、碰撞和残迹持续时间由客户端配置。

透明边、相同基准、轮廓递减和 40／64 像素水面背景可读性已在离线检查中核对。画面待用户目验。使用 Python 和 Pillow 13.0.0 在项目根目录运行 `python -B assets/maps/spring-festival-water-states-v1/prepare.py --check`，可验证源图与实际图像输入，并重放导出和预览。

[水面尺寸预览](water-states-preview.png) · [导出坐标与哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md)
