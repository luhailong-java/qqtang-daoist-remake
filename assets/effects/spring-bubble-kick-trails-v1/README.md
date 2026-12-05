# 春节糖泡踢动尾迹

东、北、西、南四道金玉尾迹用于踢动糖泡的一瞬。尾迹落在方向的后侧，淡金和青玉短线从原泡体外缘掠过。

`kick-e.png`、`kick-n.png`、`kick-w.png`、`kick-s.png` 均为 256 × 256 RGBA。中央锚点为 `(128,128)`，可放在当前糖泡的画面中心，按事件 `bubble-kicked` 的 `dx/dy` 选图。尾迹层放在泡体后侧，显示一瞬后淡出，图片保留透明核心。图集 512 × 512，左上东、右上北、左下西、右下南。

用含 Pillow 的 Python 运行 `python -B prepare.py --check`，可复验参考哈希、透明核心、图集逐像素回切和小尺寸覆盖。画面待用户目验。 [64/32 像素叠泡对照](scale-preview.png) · [逐图参考](REFERENCE_IMAGES.md) · [规格清单](manifest.json)
