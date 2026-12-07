# 冰石触发地霜

冰石 `CMEIceStone` 初始化时请求 `effect/Stone_Ice.eff`。原生代码在状态 2 更新并绘制特效，以 40 像素地块中心作为画面原点，先绘制特效，再绘制地块主体。指定客户端已装入此前缺失的配方。 [固定版路由](source-registration.json) · [当前客户端读回](installation-receipt.json)

地霜使用本项目原创冰花帧，压低图形并从地块底部展开。五组原创新关键帧完成起亮、扩散与散去。1,195 毫秒是此配方的设计长度，沿用已存在的冰图腾精灵帧间距。两种底色的预览使用项目冰柱模拟地块覆盖。冰石在实际地图的进入条件、特效重启和终止时机待实机核对。 [预览](native-contact.png) · [冰花原图与读回](../spring-native-elemental-totem-casts-v1/README.md)

隔离副本验证首次安装、重复安装、回退至原始缺文件状态以及保留不同的同名文件。 [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-ice-stone-ground-frost-v1/prepare.py --check --fixture
python -B assets/native-client-effects/spring-native-ice-stone-ground-frost-v1/prepare.py --check --verify-source --client-root $clientRoot
```
