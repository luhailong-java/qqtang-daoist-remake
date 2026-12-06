# 原生战斗预警

五个预警以不同云纹和中心图案区分危险种类，保留原生半透明显示、帧大小和落点。七条原生效果轨均按固定源的缩放和计时播放。

| 原生解码图 | 用途 | 既有轨道 |
| --- | --- | --- |
| [attack.png](attack.png) | 金色四卷云攻击提示 | `gong_ji_ti_shi.eff` |
| [poison.png](poison.png) | 青绿三旋云毒息提示 | `duxitishi.eff`、`duxitishi1.eff` |
| [fire.png](fire.png) | 橙红焰芯火焰预警 | `huoyantishi.eff`、`huoyantishi2.eff` |
| [frost.png](frost.png) | 冰青六角纹冰息预警 | `binxi_tishi.eff` |
| [lightning.png](lightning.png) | 蓝紫折光闪电预警 | `shandiantishi.eff` |

[master.png](master.png) 保存一张内置图像工具绘制的五格透明母版，实际附入[糖泡爆裂云纹](../../effects/spring-festival-v1/burst.png)、[朱红五芒印](../../maps/spring-red-five-point-seal-v1/00-broad.png)与[探险徽章](../../ui/spring-mode-badges-v1/adventure.png)作为本项目画风参考。 [提示词和来源记录](master.png.generation.json)

原生编码沿用 40 至 50 像素帧窗及中心偏移。由原创画稿确定像素与云纹的相对可见度，只取原生图的总透明度分布校准画面权重。深浅底解码检查见 [native-contact.png](native-contact.png)。逐图数据、偏移和七条既有轨的时间见 [art-evidence.json](art-evidence.json)。

`python assets/native-client-effects/spring-native-combat-warnings-v1/prepare.py --check --fixture` 可重建并检查隔离安装、重复应用和恢复。指定客户端的静态读回结果见 [installation-receipt.json](installation-receipt.json)。原生实机观感待验收。
