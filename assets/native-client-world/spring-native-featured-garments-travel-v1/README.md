# 精选衣装世界站立和行走

固定商城 `Commodity.ini` 的四个精选商品直接绑定 `object/cladorn` 下的原生散装资源，见[商品与资源对应记录](routing-evidence.json)。原有库存图标保留。本批为穿到角色身上的躯干层，取同商品原有原创库存图的纹样和配色，并把[已用的原创世界衣装母图](../spring-native-body-adornment-motion-v1/coat-master.png)作为每次生成的第二张实际输入图。

| 商品 | 生成时的第一张参考 | 原创生成图与用途 | 原生帧窗预览 |
| --- | --- | --- | --- |
| 4694 撒哈拉勇者 | [class-339 库存图](../../native-client-ui/cladorn-extra-v1/painted-cells/class-339.png) | [金流苏披肩](4694-master.png)供 `cladorn549` 站立及行走，[生成回执](4694-master.png.generation.json) | [站立](4694/stand-native-contact.png) · [行走](4694/walk-native-contact.png) |
| 4693 河童服 | [class-338 库存图](../../native-client-ui/cladorn-extra-v1/painted-cells/class-338.png) | [青蛙腹片和背壳袍](4693-master.png)供 `cladorn548` 站立及行走，[生成回执](4693-master.png.generation.json) | [站立](4693/stand-native-contact.png) · [行走](4693/walk-native-contact.png) |
| 4692 罗宾汉服 | [class-337 库存图](../../native-client-ui/cladorn-extra-v1/painted-cells/class-337.png) | [红领巾和卷袖短衣](4692-master.png)供 `cladorn547` 站立及行走，[生成回执](4692-master.png.generation.json) | [站立](4692/stand-native-contact.png) · [行走](4692/walk-native-contact.png) |
| 4691 加勒比海王子服 | [class-336 库存图](../../native-client-ui/cladorn-extra-v1/painted-cells/class-336.png) | [钴蓝金边短袍](4691-master.png)供 `cladorn546` 彩色和灰阶站立及行走，[生成回执](4691-master.png.generation.json) | [彩色站立](4691/stand-native-contact.png) · [彩色行走](4691/walk-native-contact.png) · [灰阶站立](4691/stand_m-native-contact.png) · [灰阶行走](4691/walk_m-native-contact.png) |

每张原创透明图有右侧、背面、正面三行。成包从原生关系生成左侧镜像，同时保留各方向原有站走帧、重复帧和精确镜像关系。八条彩色资源为 BGRA8，4691 的两条 `_m` 资源从同件短袍转换成灰阶，保留 RGB565A32。十条资源共 152 个帧位，保留原生画布、每帧尺寸、坐标和其余封装字节。Alpha ≥ 32 时，所有轮廓窗边坐标与旧资源一致，轮廓内可见像素数相对变化上限为 26.62%，出现在金色披肩流苏的行走帧。[逐帧复核](render-evidence.json)

隔离基线 `original-result-adventure-isolation-0542a432` 的十条路径均以原始散装字节存在。离线夹具验证了预检、应用、逐路径读回、重复应用和按字节恢复。客户端穿戴叠层与实时动效还需实机目验。[安装清单](overlay/manifest.json) · [夹具回执](overlay/fixture-receipt.json)

```powershell
python assets/native-client-world/spring-native-featured-garments-travel-v1/prepare.py --check --fixture --verify-baseline .artifacts/online-art-20261206/original-result-adventure-isolation-0542a432/client
```
