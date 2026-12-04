# 四向受击美术交付

关羽、林冲、孙悟空、赵云各有四张受击关键帧和一张四格图。动作是短促后仰或压低肩膝，武器与原角色造型相符。每张单帧为 256×256 RGBA，每张四格图为 512×512 RGBA，无修边、旋转或额外间距。

| 文件 | 朝向 | 四格左上坐标 |
| --- | --- | --- |
| `hurt-e.png` | E，面朝屏幕右 | `(0, 0)` |
| `hurt-n.png` | N，背对观者 | `(256, 0)` |
| `hurt-w.png` | W，面朝屏幕左 | `(0, 256)` |
| `hurt-s.png` | S，面朝观者 | `(256, 256)` |

每格都是 256×256。脚底锚点取图左上原点下的 `(128, 224)`，换算成自左下原点的归一化坐标为 `(0.5, 0.125)`。完整方向、单帧与整图哈希、格框和可见框都在 [资源清单](manifest.json)。`master-v1.png` 是本次生成的 1254×1254 母图。导出时间以现有玩法和后续动作设计决定。

[站姿与受击对照](standing-and-hurt.png) 每对左侧为同方向原站姿，右侧为新受击帧，脚底位于同一横线。对照实际使用 `assets/characters/classics-independent-battle-v1/{guan-yu,lin-chong,sun-wukong,zhao-yun}/{e,n,w,s}.png` 的 16 张搜索路径与本目录各角色的 16 张 `hurt-*.png` 单帧，完整文件详见 [对照源路径](PREVIEW_INPUTS.md)。

画稿的内置生成附件、母图和逐个成图用途分别见 [关羽](guan-yu/REFERENCE_IMAGES.md)、[林冲](lin-chong/REFERENCE_IMAGES.md)、[孙悟空](sun-wukong/REFERENCE_IMAGES.md)、[赵云](zhao-yun/REFERENCE_IMAGES.md)。四格切回 16 张单帧的 SHA-256 与各自导出一致，并通过透明度、实际接地位置及可见像素防裁切检查。玩家目验待完成。

交付包括透明单帧、四格图、母图、参考文件、提示词、坐标及核验记录。每个方向为一个受击关键相位，进出过渡、完整动画和相应时长仍待制作或确认。

离线逐字节复验用 Python 3.14.3 和 Pillow 13.0.0。项目或交付分支根目录运行 `python -B assets/characters/classics-hurt-directions-v1/prepare.py --check`。
