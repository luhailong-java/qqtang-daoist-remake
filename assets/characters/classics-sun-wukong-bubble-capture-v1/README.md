# 孙悟空入泡与困中动作

沿用已入场的金箍、虎纹裤、长尾和金箍棒。四张道家 Q 版春节动作依次为玉泡升起、玉泡闭合、泡中向左挣动、泡中向右挣动。单张画布 256 × 256 RGBA，图集 1024 × 256 RGBA。

坐标原点在左上。地面锚点为 (128,224)，闭合态泡心为 (128,120)。入泡使用第一、二帧。困中按第二、三、第二、第四帧循环。全程预览接上上一批同角色出泡帧后回到站姿。

帧序用于离线复验。正式节拍、挂点和新画面待用户目验。原图、实际生成实参、坐标与参考均在此目录。

在仓库根目录用已安装 Pillow 的 Python 执行 python -B assets/characters/classics-sun-wukong-bubble-capture-v1/prepare.py --check 复验。

[完整动作预览](capture-sequence.gif) · [帧序对照](capture-sequence.png) · [困中循环](hold-preview.gif) · [图集、挂点和哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) · [提示词](prompt-v1.txt)
