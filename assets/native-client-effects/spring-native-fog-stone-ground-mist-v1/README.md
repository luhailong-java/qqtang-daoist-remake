# 雾石触发贴地游雾

雾石 `CMEFogStone` 初始化时请求 `effect/Stone_Fog.eff`。固定版在状态 2 更新和绘制特效，原点在 40 像素地块中心，先绘游雾再绘地块主体。新版配方用项目原创云气卷纹 `magic0007` 营造雾边，用横向风丝 `magic0096` 托出低处的浅色雾带。 [固定版路由及素材](source-registration.json) · [深浅地面对照](native-contact.png)

两条轨道分别沿用对应原生图集的 55 与 50 毫秒帧间隔，使用错开的起点，把雾气散在石脚下。800 毫秒是本次新配方的画面长度。石头出现的位置、状态进入时机和实机层叠效果待核对。

配方原位添加、重复操作和恢复原始缺文件状态均通过隔离核验。指定客户端已装配雾石配方，并读回两层原创图形与配方哈希。 [配方清单](manifest.json) · [隔离回执](fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-fog-stone-ground-mist-v1/prepare.py --check --fixture
python -B assets/native-client-effects/spring-native-fog-stone-ground-mist-v1/prepare.py --check --verify-source --client-root $clientRoot
```
