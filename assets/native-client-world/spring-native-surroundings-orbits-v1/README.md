# 转轮与金钱绕身动画

两款环绕饰物安装到四向站立、行走路径，共 96 个非空帧位。逐帧核对两档透明度下的面部遮挡、挂点、复帧和镜像关系。

| 商品 | 实际使用的原创画面 | 动画用途 |
| --- | --- | --- |
| 4536 金玉踏轮 | [踏轮原画](../../items/surroundings/icons/4536-golden-circus-walking-wheel.png) | 环架按镜头可见宽度手绘金边和玉色副轨，沿旋转轨迹使用原画的如意花与玉珠。[四向叠放](4536/native-contact.png) |
| 4557 福钱绕身 | [福钱原画](../../items/surroundings/icons/4557-auspicious-gold-coin-aura.png) | 五种钱面和厚边从同款原画切出，按六拍交替变化角度和相对位置。[四向叠放](4557/native-contact.png) |

[装配清单](spring-native-surroundings-orbits-v1-loose-transaction/manifest.json) · [原画、帧位与遮挡测量](render-evidence.json) · [隔离装配、重复应用和恢复](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

4562 光带首帧和 4641 云灵第三拍仍需调整透明轮廓或挂点。已打包两款的实机换装与节拍待走查。

```powershell
python -B assets/native-client-world/spring-native-surroundings-orbits-v1/prepare.py --check --fixture
```
