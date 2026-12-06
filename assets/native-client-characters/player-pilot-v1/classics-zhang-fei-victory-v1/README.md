# 张飞胜利动作

张飞屈膝蓄势、举拳跳起，带着笑意落地。四幅新画延续项目原创张飞的浓须、黑头巾、玉金肩甲与朱砂宽带，保留短身厚甲的形状。 [透明母版](master.png) · [原生像素预览](native-review.png) · [生图记录](master.png.generation.json)

项目原生生产计划将张飞分配到 Role16。`cloth11601_win.img` 的 4 个帧位均是不同画面，按固定源包四个带偏移的原生窗口导出。落地基准为 y81，腾跃最高帧底线为 y76。原生窗口边界误差在 1 像素内，两档透明像素面积误差在 7% 内。该动作的 `_m` 灰色伴随层仍待确认加载语义。 [分配、绑定和帧窗](source-geometry.json) · [逐帧清单](manifest.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhang-fei-victory-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-zhang-fei-victory-v1/prepare.py --check --verify-source
```

胜利动作已装入指定原生客户端，四个帧位逐帧通过读回。 [安装回执](installation-receipt.json)
