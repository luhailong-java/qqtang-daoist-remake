# 林冲待机与落葫动作

林冲先眨眼，抬掌端详玉坠。玉坠滑落时他低头追看，落地化成青金小光点，逐渐淡去。项目已有原创正向立绘提供造型参考，另生成了六个角色原画和三个玉坠／光点图元。 [原生分镜](native-review.png) · [角色生成记录](master-poses.png.generation.json) · [玉坠生成记录](master-talisman.png.generation.json)

`object/cloth/cloth11501_wait.img` 沿用单方向 18 个帧位，其中 16 个不同画面。两处重复位置、100×100 演员坐标和逐帧带符号偏移均由固定源包复验。身体站在 y81 线，最后七个帧位让落地光点延伸到 y87 窗口。原生透明轮廓误差在 1 像素和 8% 的面积范围内。 [逐帧清单](manifest.json) · [原生窗口](source-geometry.json)

本批覆盖默认待机动作。实机动效与同名 `_m` 灰色伴随资源的加载语义仍待确认。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-idle-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-idle-v1/prepare.py --check --verify-source
```

待机动作已装入指定原生客户端，18 个帧位逐帧读回。 [安装回执](installation-receipt.json)
