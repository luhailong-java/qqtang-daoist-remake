# 八款原创入场动画

八款均以项目先前已装配的商城原画为主视觉，另外绘制星彩轨迹、金印云圈、火流星拖尾、兔灯光弧或分离的彩纸，按原生帧位逐张改变各层的空间位置、轮廓与显隐。

| 物品 | 原生路径 | 帧位 | 预览 |
| --- | --- | ---: | --- |
| 1896 魔法印入场 | `object/enter/enter35_stand.img` | 11 | [青玉印结成并淡出](35/motion-preview.png) |
| 1897 星之尘 | `object/enter/enter36_stand.img` | 7 | [青珠升起与双轨星云](36/motion-preview.png) |
| 2190 流星夜 | `object/enter/enter45_stand.img` | 4 | [月钩横移与流星雨](45/motion-preview.png) |
| 2191 爱之心 | `object/enter/enter46_stand.img` | 4 | [对心与升起的碎心光](46/motion-preview.png) |
| 2548 福到了 | `object/enter/enter50_stand.img` | 12 | [福签落位、摆动并收束](50/motion-preview.png) |
| 2549 飞火流星 | `object/enter/enter51_stand.img` | 10 | [三颗火流星掠过](51/motion-preview.png) |
| 3909 捣药小玉兔 | `object/enter/enter73_stand.img` | 12 | [玉兔、月灯与金尘](73/motion-preview.png) |
| 4265 彩条爆球 | `object/enter/enter80_stand.img` | 12 | [气球抬升、彩纸翻飞](80/motion-preview.png) |

八件均在物品表和商品表登记为同一 `enter` 资源号。保持原生 100×100、单方向、RGB565/Alpha5、原点和帧头；七件按原档保持不透明，彩条爆球保留透明背景、最大透明值和随帧变化的透明面积。魔法印首尾及福签尾部的像素别名保留。没有使用源 RGB 或复用源逐像素遮罩。 [逐帧合成](native-contact.png) · [路线、原画与帧几何](source-geometry.json)

共 8 路／72 帧的原生导出。各 PNG 与实际原生解码逐像素对应。隔离副本通过安装、重复安装和逐字节还原。动画预览以 105 毫秒显示一帧，只用于对比组成、力度和连贯度。指定客户端的实际触发点、合成层次和帧时长待实机验收。 [安装清单](featured-entrance-animation-loose-v1/manifest.json) · [隔离回执](featured-entrance-animation-loose-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-featured-entrance-motion-v1/prepare.py --check --verify-source --fixture
```

附加 `--verify-client <客户端目录>` 可只读核对指定客户端的物品和商品注册、原图库哈希以及八条装配路径。
