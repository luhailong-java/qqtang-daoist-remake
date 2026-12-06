# 张飞失利与哭泣动作

张飞抬起双拳、闭眼抹泪，然后收拳抿嘴。新画保留项目原创头巾、短浓须与厚实的玉金甲，含两滴青泪的画面在原生窗口检查。 [透明母版](master.png) · [原生像素预览](native-review.png) · [生图记录](master.png.generation.json)

Role16 的 `die`、`cry`、`lose` 默认 `cloth11601` 路径独占，三个源容器逐字节相同，各用四个帧位。沿用两个画面交替出现、脚底 y81，以及每个帧位的原生窗口和偏移。对应 `_m` 伴随层加载语义与实机播放仍待验收。 [帧窗与角色绑定](source-geometry.json) · [逐帧清单](manifest.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhang-fei-defeat-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-zhang-fei-defeat-v1/prepare.py --check --verify-source
```

三个默认失败动作已装入指定原生客户端并逐帧读回，共 12 个位置。 [安装回执](installation-receipt.json)
