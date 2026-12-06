# 抢包山教程站立图元

补齐 `bun06_8.map` 使用的 8002 青玉叶砖、8009 红顶包子铺和 8010 青顶包子铺。三项均采用本项目原有 4 倍画稿。包子铺保留屏显框，青玉砖保留顶面缺口和叶片。

裁去自有画稿的外部透明留边后，以原生窗口重新注册。最长短边的比例校正低于 6%。新图与原容器的画布、模式、帧位和偏移逐项匹配，读回图在 Alpha 8 和 Alpha 32 两个阈值下的边界完全一致，面积变化小于 5%。 [原生资源及读回帧](manifest.json)

```powershell
python -B assets/maps/spring-native-tutorial-bun-completion-v1/standing/prepare.py --check
```

命令加上 `--capture-source` 时，同时复验本地固定原包的数字头和轮廓统计。实际回放画面待实机验收。
