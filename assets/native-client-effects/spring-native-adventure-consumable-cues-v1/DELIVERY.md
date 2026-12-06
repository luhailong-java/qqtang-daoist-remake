# 原生探险消耗品提示

15 种探险道具沿用项目原创道具图，按实际 `.eff` 消费轨重新配准到原生游戏画面。各轨的位移、关键帧时间与透明度写法沿用固定客户端文件。下表的原生图由安装载荷解码得到，尺寸为 22×28 至 50×54 像素。

| 用途 | 已有原创图 | 原生解码图 | 效果轨 |
| --- | --- | --- | --- |
| 小体力药水 | [20044](../../items/icons/20044-small-stamina.png) | [small-stamina.png](small-stamina.png) | `xiaotili_yaoshui.eff` |
| 中体力药水 | [20045](../../items/icons/20045-medium-stamina.png) | [medium-stamina.png](medium-stamina.png) | `zhongtili_yaoshui.eff` |
| 大体力药水 | [20043](../../items/icons/20043-large-stamina.png) | [large-stamina.png](large-stamina.png) | `datiliyaoshui.eff` |
| 医疗包 | [20050](../../items/icons/20050-medical-kit.png) | [medical-kit.png](medical-kit.png) | `yiliaobao.eff` |
| 急救包 | [20036](../../items/icons/20036-revival-satchel.png) | [revival-satchel.png](revival-satchel.png) | `jijiubao.eff` |
| 无敌药剂 | [20047](../../items/icons/20047-invincibility.png) | [invincibility.png](invincibility.png) | `wudi_yaoshui.eff` |
| 力量之源 | [20039](../../items/icons/20039-power-source.png) | [power-source.png](power-source.png) | `liliang_yaoshui.eff` |
| 黑萎草 | [20034](../../items/icons/20034-withered-herb.png) | [withered-herb.png](withered-herb.png) | `heiweicao.eff` |
| 盖亚之种 | [20030](../../items/icons/20030-gaia-seed.png) | [gaia-seed.png](gaia-seed.png) | `gaiyazhizhong.eff` |
| 玫瑰药水 | [20040](../../items/icons/20040-rose-potion.png) | [rose-potion.png](rose-potion.png) | `meiguiyaoshui.eff` |
| 嘲笑药水 | [20028](../../items/icons/20028-taunt-potion.png) | [taunt-potion.png](taunt-potion.png) | `chaoxiaoyaoshui.eff` |
| 过期的牛奶 | [20032](../../items/icons/20032-expired-milk.png) | [expired-milk.png](expired-milk.png) | `guoqiniunai.eff` |
| 超强的泻药 | [20027](../../items/icons/20027-comic-herb-jar.png) | [comic-herb-jar.png](comic-herb-jar.png) | `chaoqiangxieyao.eff` |
| 无限的糖浆 | [20048](../../items/icons/20048-endless-syrup.png) | [endless-syrup.png](endless-syrup.png) | `wuxiantangjiang.eff` |
| 酷比的力量 | [20038](../../items/icons/20038-recovery-glove.png) | [recovery-glove.png](recovery-glove.png) | `kubideliliang.eff` |

[深浅底原尺寸核对图](native-contact.png)与[逐图来源记录](art-evidence.json)记录输入原创图、原始母版、生图记录、实际透明轮廓、帧偏移和轨关键时间。附加的空间光效仍使用原有效果。可运行 `python assets/native-client-effects/spring-native-adventure-consumable-cues-v1/prepare.py --check --fixture` 重放固定基底的编译、安装、逐资源读回、重复安装与恢复。 [隔离安装回执](adventure-cues-fixture-v1/fixture-receipt.json)
