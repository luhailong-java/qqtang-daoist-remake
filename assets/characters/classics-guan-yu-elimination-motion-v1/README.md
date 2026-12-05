# 关羽 · 四向淘汰下沉过渡

在关羽对局的既有站姿与单膝触地之间，每个方向增加一张沉肩屈膝、借青龙偃月刀支撑的过渡帧。脸部可见的方向保持低眉，背面保留巾结、后腰带和金色肩甲。图中支撑靴接地，另一侧的膝还在向下移动。

| 帧文件 | 朝向 | 在 512 × 512 图集的左上坐标 |
| --- | --- | --- |
| `transition-e.png` | 朝右侧面 | `(0, 0)` |
| `transition-n.png` | 背面 | `(256, 0)` |
| `transition-w.png` | 朝左侧面 | `(0, 256)` |
| `transition-s.png` | 正面 | `(256, 256)` |

单帧为 256 × 256 RGBA。四帧共用左上坐标系中的地面锚点 `(128, 224)`，从左下归一化为 `(0.5, 0.125)`。清单给出四张原稿的对应采样、支撑靴、下落膝、青龙刀握点、刀尾的像素坐标及相对地面锚点偏移。

[三相静帧对照](three-phase-preview.png) · [朝右动图](e-three-phase.gif) · [背面动图](n-three-phase.gif) · [朝左动图](w-three-phase.gif) · [正面动图](s-three-phase.gif)

三相按站立、过渡、淘汰末帧的顺序预览。动图暂用 250、160、320 毫秒供离线查看，画面风格和动作节奏待用户目验。

```sh
python -B assets/characters/classics-guan-yu-elimination-motion-v1/prepare.py --check
```

[导入规格、坐标和哈希](manifest.json) · [逐图参考及原稿](REFERENCE_IMAGES.md)
