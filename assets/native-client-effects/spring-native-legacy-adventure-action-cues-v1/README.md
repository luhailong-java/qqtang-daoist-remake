# 探险攻击、蓄势与通用药剂效果

| 原生资源 | 场内用途 | 实际上传的原创参考 | 透明母图 |
| --- | --- | --- | --- |
| 30、31、46 | 穿墙掠环、火弹和蓄势红圈 | [火系警示](../spring-native-combat-warnings-v1/fire.png) · [镰光](../spring-native-qi-and-scythe-v1/scythe-master.png) | [三类关键帧](ember-and-ring/master.png) · [生成回执](ember-and-ring/generation.json) |
| 32、33 | 旋转星流及并行窄光轨 | [雷系警示](../spring-native-combat-warnings-v1/lightning.png) · [玩家定位光](../spring-native-player-locator-v1/master.png) | [双轨关键帧](rotating-qi/master.png) · [生成回执](rotating-qi/generation.json) |
| 36、37、38 | 夜灵、吸入星旋及紫色烟散 | [玉夜蝠行走](../../native-client-world/spring-native-pet-growth-jade-night-bat-v1/58/walk/contact.png) · [原创烟云](../spring-native-jar-and-burst-mist-v1/master.png) | [三类关键帧](night-spirit/master.png) · [生成回执](night-spirit/generation.json) |
| 42、43 | 通用药水回光和解毒亮滴 | [万能药提示](../spring-native-consumable-cues-v1/universal.png) · [解毒提示](../spring-native-consumable-cues-v1/antidote.png) | [双轨关键帧](medicine-light/master.png) · [生成回执](medicine-light/generation.json) |

原生资源的帧头、帧窗和挂点均经复核。33 号保留四个登记空槽。37 号将原创透明星尘装入原生黑底光效窗口。所有引用 EFF 均按原生字节验证键时、偏移、角度、缩放和色调。静态时窗展示本批轨的插入和消退，实际播放待实机验收。

[旋星法阵时窗](time-windows/xuanzhuannengliangqiu/contact.png) · [夜灵时窗](time-windows/emo/contact.png) · [万能药时窗](time-windows/wanneng_yaoshui/contact.png) · [解毒药时窗](time-windows/jieduyao/contact.png) · [逐帧和时窗索引](art-evidence.json) · [安装清单](original-adventure-action-cues-packed-v1/manifest.json) · [隔离回执](original-adventure-action-cues-packed-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-legacy-adventure-action-cues-v1/prepare.py --check --fixture
```
