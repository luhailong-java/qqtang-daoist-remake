# 激斗和竞技地面光环

固定客户端的 `CMEHaloExcite` 和 `CMEHaloCompete` 各自加载一份光环配方。两类地块收到事件 9 后进入状态 7，在 40 像素地块中心先画光环，再画地块主体，3,000 毫秒后返回状态 6。指定客户端的两条原缺失路径均已加入原创配方并读回。 [原生路由](source-registration.json) · [指定客户端读回](installation-receipt.json)

激斗地块用暖金云焰，竞技地块用蓝白电光。两份配方各有持续的浅色环及一条原有原创图形动画。环面缩窄并降低覆盖强度，保留透出的地面，开始和结束均收至透明。原生状态窗口内分别使用 12 帧和 20 帧序列，配置帧间距为 250 和 150 毫秒。预览演示线性过渡与静态采样。实际关卡、覆盖层和播放节拍仍待实机核验。 [两种地面预览](native-contact.png) · [焰光和电光原画](../spring-native-elemental-totem-casts-v1/README.md) · [原创环体](../spring-native-portal-transition-v1/README.md)

两个文件分别通过隔离安装、重复安装、回退到原先的缺文件状态，以及保留不同的同名文件。 [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-halo-floor-cues-v1/prepare.py --check --fixture
python -B assets/native-client-effects/spring-native-halo-floor-cues-v1/prepare.py --check --verify-source --client-root $clientRoot
```
