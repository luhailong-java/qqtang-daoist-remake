# 林冲胜利动作

林冲在胜利时收拳、屈膝、腾跃再落地。五幅原创画面延续已采用的乌蓝冠、短须、蓝衣红带与黑金靴。此动作空手庆祝。以已有项目正向立绘作风格参考，生成一张 1536×1024 的透明母版。 [透明母版](master.png) · [生图记录](master.png.generation.json) · [原生像素预览](native-review.png)

`object/cloth/cloth11501_win.img` 沿用 Role15 的单方向原生容器。六个帧位中，第 2 和第 4 位相同。沿用 100×100 演员画布，双脚底线在跳起时抬高 9 像素。重建过程保留帧头，透明像素边界偏差在 1 像素以内，面积偏差在 8% 以内。 [逐帧清单](manifest.json) · [原生窗口与绑定](source-geometry.json)

同名 `_m` 灰色伴随资源的加载语义尚未确认。本候选覆盖默认胜利层，实机动作与原生结算验收仍待进行。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-victory-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-victory-v1/prepare.py --check --verify-source
```

默认胜利动作已装入指定原生客户端，六个帧位逐帧通过读回。 [安装回执](installation-receipt.json)
