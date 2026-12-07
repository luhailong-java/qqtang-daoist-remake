# 原生婚礼烟花

婚礼结束确认会读取九版配方 `effect/lihua2.eff`。本批重绘两条共 56 个原生帧位。心焰从金色引线升起，沿金线绽开后转桃粉，`magic0187.img` 每 80 毫秒一帧，于 2,240 毫秒结束。花焰以暖金和珠白点亮，再放出青、蓝、紫、粉色花星，`magic0186.img` 每 100 毫秒一帧，余烬持续至 2,800 毫秒。花芯与卷焰来自项目的心形花火库存原画和云火原画。 [合成帧序](native-combined.png) · [双轨动图](native-motion.png)

两个图像来自共享封包图像槽。八份使用它们的配方均按原 SHA-256 核对，保留各自的帧间隔、起停时间、叠放、偏移、旋转和缩放。婚礼合成预览按两个原生间隔推进，在 2,240 毫秒后只保留花焰。其他配方的对照图只展示本批两轨，供核对错峰、偏移和转向。 [共享配方取证](source-routing.json) · [共享两轨对照](native-shared-consumers.png) · [逐帧回执](render-evidence.json)

在仓库根目录运行。需要 Python 3.11+、Pillow、`.artifacts/reference-inputs` 中固定 ZIP 及原始 `object.pkg` 和 `object.idx`。

```powershell
python -B assets/native-client-effects/spring-native-wedding-fireworks-v1/prepare.py --check --fixture
```

加 `--verify-client $clientRoot` 可只读验证指定客户端的婚礼入口、所有共享配方和两个包内资源。指定客户端已装配并逐帧读回。隔离副本可回滚，实际画面、加色混合与音画同步待实机验收。 [固定包清单](wedding-fireworks-fixture-v1/manifest.json) · [隔离回执](wedding-fireworks-fixture-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)
