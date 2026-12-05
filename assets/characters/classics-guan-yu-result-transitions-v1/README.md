# 关羽胜败中间帧

新绘胜利和落败各一张道家 Q 版正视过渡。胜利帧表现抬拳回落、笑意收拢，落败帧表现垂眼沉肩、空手下移。两枚原画延续现有关羽的青绿袍、金肩甲、长髯、双靴与单柄青龙刀，武器始终在画面左侧。

| 文件 | 用途 |
| --- | --- |
| [victory-mid.png](victory-mid.png) | 放在既有 `victory-01.png` 与 `victory-02.png` 之间 |
| [defeat-mid.png](defeat-mid.png) | 放在既有 `defeat-01.png` 与 `defeat-02.png` 之间 |
| [result-mid-atlas.png](result-mid-atlas.png) | 512 × 256 RGBA，左胜右败，各格 256 × 256 |

两个单帧都是 256 × 256 RGBA，脚底锚点从左上计量为 `(128,224)`，从左下归一化为 `(0.5,0.125)`。按 Alpha ≥ 24 计，两帧可见高度均为 175 像素，最下可见像素在 y = 224。预览交插既有首尾两帧，展示三相各 180、120、200 毫秒的审画节拍。实际画面及正式节拍待目验。

源图采用内置图像生成，原稿、提交实参和回执均随组保留。从项目根目录执行 `python -B assets/characters/classics-guan-yu-result-transitions-v1/prepare.py --check` 可复验透明度、图集复拼、GIF 帧次与节拍及文件哈希。

[三相对照](three-phase-preview.png) · [胜利预览](victory-loop.gif) · [落败预览](defeat-loop.gif) · [坐标和哈希](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) · [实际提示词](prompt-v1.txt)
