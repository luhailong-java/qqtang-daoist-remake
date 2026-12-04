# 孙悟空正背跑步中间帧

保留金箍、虎纹裤、长尾、金箍棒，正面和背面各补绘两张腾空过渡。单帧 256 × 256 RGBA，四格图集 512 × 512 RGBA。

每个方向用着地 A、腾空 A、着地 B、腾空 B 连播。旧着地帧从原文件读取。虚拟地面点从左上计量为 (128,224)，轴心从左下归一化后为 (0.5,0.125)。每格的靴底测点、裁切和轴心见清单。

预览节拍为离线检查建议，画面及正式节拍待目验。保留全部原始母图、工具实参及回执。

在仓库根目录运行 `python -B assets/characters/classics-sun-wukong-s-n-air-phases-v1/prepare.py --check` 可重放透明导出与两条动图。

[四相对照](run-cycle-preview.png) · [正面循环](s-loop.gif) · [背面循环](n-loop.gif) · [裁切和坐标](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) · [实际提示词](prompt-v1.txt)
