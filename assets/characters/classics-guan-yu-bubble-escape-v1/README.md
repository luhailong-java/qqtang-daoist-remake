# 关羽出泡动作

四张道家 Q 版动作与图集合并交付。青绿战袍、长须和青龙偃月刀沿用已有游戏美术。动作顺序为泡沿开裂、泡壁张开、落地、恢复持兵器的正面站姿。

单帧为 256 × 256 RGBA，图集为 1024 × 256 RGBA。地面锚点从左上计量是 `(128,224)`，从左下计量的归一化轴心为 `(0.5,0.125)`。前两帧最低靴底分别定位到第 198、211 行，后两帧着地线为第 224 行。清单列出胸口、靴底、适用帧的泡心和武器握点。

离线预览在新动作前后放入现有困泡与站姿对照，预览帧时间用于审画。画面、正式节拍和挂点仍待目验。

使用已安装 Pillow 的 Python，在仓库根目录执行 `python -B assets/characters/classics-guan-yu-bubble-escape-v1/prepare.py --check` 可复验透明帧、图集和逐图来源。

[帧对照](escape-preview.png) · [动作预览](escape-preview.gif) · [切片与挂点](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) · [原始提示词](prompt-v1.txt)
