# 玄纹夜蝠翼原生佩戴动作

玄纹夜蝠翼是装备 26，在原生目录对应 `fpack2`。侧向单翼由掀开、半收和贴拢三幅画面构成，另一侧逐像素镜像。双翼朝向也保留三段开合，红漆翼骨、深紫翼膜和金色铰扣沿用项目的库存美术。 [原生动作预览](native-contact.png) · [原创库存图](../../items/wing-adornments/spirit-wings-a/26-ink-bat-wings.png)

固定源包中的站和走共用字节一致的 DIMG。本批两条登记共 32 个帧位，保留原有重复帧、镜像、画布、单帧尺寸和偏移。编码读回的两档透明边界偏差最多 1 像素，面积偏差最多 11.87%。轮廓和挂点的实际游戏显示，扇动节奏与角色服装叠放仍待实机验收。 [源帧证据](source-geometry.json) · [编码读回](render-evidence.json) · [交付清单](manifest.json)

双翼图集用内置图像生成工具，以项目的同编号库存画稿为实际参考。贴拢侧翼使用第二次内置生成，实际参考为该库存画稿和第一次完整图集。宿主未披露实际模型与画质。 [图集生成回执](wing-atlas.png.generation.json) · [贴拢帧生成回执](folded-wing.png.generation.json)

从仓库根目录运行 `python -B assets/native-client-world/spring-native-night-bat-wings-v1/prepare.py --check` 可离线重放。附加 `--verify-source` 核对固定源包，附加 `--verify-client <目录>` 核对指定客户端的两条原生资源。
