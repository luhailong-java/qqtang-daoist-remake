# 孙悟空四向淘汰收势

对局中淘汰后，孙悟空低头单膝落地，一手支膝，一手压低金箍棒。金冠、红巾、玉带、虎纹衣与卷尾沿用现有对局造型。四色方向按东朝右、北为背面、西朝左、南为正面导出。

`eliminated-e.png`、`eliminated-n.png`、`eliminated-w.png` 和 `eliminated-s.png` 为 256 × 256 RGBA。图集 `eliminated-atlas.png` 为 512 × 512，左上东、右上北、左下西、右下南。以左上坐标 `(128,224)` 为共同地面锚点，等价左下归一化 `(0.5,0.125)`，清单另记录各向兵器握持点。

供对局 `eliminated` 事件最后位置和朝向选择收势。使用含 Pillow 的 Python 运行 `python -B prepare.py --check` 可复验图集回切、透明与脚底、握点和来源。画面仍待用户目验。 [方向预览](direction-preview.png) · [逐图参考](REFERENCE_IMAGES.md) · [导出清单](manifest.json)
