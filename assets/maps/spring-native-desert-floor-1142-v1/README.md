# 教程一沙漠地面

`desert11_8.map` 的第 2 层有 185 个图元 1142。复用该编号的原创沙纹，从 160 × 160 成图取居中的 148 × 148 正方形，等比缩到原生 40 × 40。均匀的沙面保留细颗粒，透明留边已清除，两轴各自的相接边做了渐变处理。 [原始画稿](../desert/pieces/1142-desert-v1.png) · [原生比例重复预览](floor-repeat-preview.png)

原生文件保留一帧、一个方向和 `[0,0]` 偏移。解码后 1,600 个像素全部不透明，左右和上下的相接边逐像素一致。教程实际画面仍待实机验收。 [原生导出清单](manifest.json)

```powershell
python -B assets/maps/spring-native-desert-floor-1142-v1/prepare.py --check --verify-source
```

复验命令省略 `--verify-source` 时，只重建原创导出和重复预览。

指定原生客户端已装入此地砖。本次仅追加 1142 对应的包内图像，隔离试装、重复安装和字节级回滚均已通过。 [安装清单](desert1142-overlay-v1/manifest.json) · [实际安装回执](installation-receipt.json)
