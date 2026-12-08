# 探险准备阶段光效

| 技能 | 固定登记 | 本项目装配 | 所需原生图像 |
| --- | --- | --- | --- |
| 21025 | `effect/xuli2.eff`，500 ms，偏移 X 10／Y 20 | [新配方](xuli2.eff)。采用同族死镰技能 21029 的固定 `effect/xuli.eff` 两层结构、位置与尺度，重新制作 500 ms 的起势、聚光和收尾。固定版未发现 `xuli2.eff` 的原配方。 | `magic0007`、`magic0049` |
| 21041 | `effect/zhangyuguangquan1.eff`，10000 ms，偏移 X 10／Y 20 | [精确字节别名](zhangyuguangquan1.eff)。固定 `effect/zhangyu_guangquan1.eff` 的两条轨道分别在 0／1000 ms 和 0／500／1000 ms 取键。 | `magic0008` |
| 21042 | `effect/zhangyuguangquan1.eff`，5000 ms，偏移 X 10／Y 20 | 同一光圈别名。保留固定配方和准备时长，配方在更长准备窗中的实际播放与重复行为待实机确认。 | `magic0008` |

固定道具表中的技能登记、原有 `effect/xuli.eff` 和 `effect/zhangyu_guangquan1.eff` 可按原散列复核。三套图像沿用项目已有原创成品，并在清单记录各自所需的最终原生文件与散列。本次编排使用已有原创画面。

[静态时间轴预览](static-timeline-preview.png) · [松散资源安装清单](manifest.json) · [原生登记字节与对照配方](source-registration.json) · [隔离安装与还原回执](fixture-receipt.json)

隔离用例覆盖两个路径从缺档开始的应用、读回、重复应用、还原与重复还原，并验证原配方与注册表文件的字节保持一致。对局内实际准备光效待走查。

```powershell
python -B assets/native-client-effects/spring-native-adventure-prepare-recipes-v1/prepare.py --check --fixture
```
