# 林冲失利与哭泣动作

从项目林冲原创正向立绘延续乌蓝冠、短须、蓝衣红带和黑金靴。两幅新绘表现林冲屈膝抿嘴、含着两滴青泪，由抬拳捂脸过渡到张眼并收拳。两幅看向同一方向，鞋底位于同一地线。 [透明母版](master.png) · [生图记录](master.png.generation.json) · [1× 与放大预览](native-review.png)

源角色的 `die`、`cry`、`lose` 三条默认 `cloth11501` 资源字节相同，都有 4 个帧位。沿用其两幅画面交替重复的关系及 100×100 演员坐标。原生解码验证逐帧带符号偏移、透明像素覆盖和重复关系。对应 `_m` 伴随资源的加载语义仍待确认。三条默认路径仍待原生实速验收。 [逐帧清单](manifest.json) · [原生窗口与绑定](source-geometry.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-defeat-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-defeat-v1/prepare.py --check --verify-source
```

三个默认动作路径已装入指定原生客户端，逐帧读回合计 12 个位置。 [安装回执](installation-receipt.json)
