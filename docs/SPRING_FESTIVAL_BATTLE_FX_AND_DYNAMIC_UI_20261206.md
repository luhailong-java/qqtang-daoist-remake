# 《灵葫大作战》春节对局特效与动态界面

本次分 12 批交付 64 张透明导出帧及状态图。循环或单次预览、逐图引用、触发事件和坐标均可在各批目录回查。导出帧含沿用的原峰值、原徽章和静态状态。新画均使用项目图实传参考，请求 `gpt-image-2.6-sunburst`、`max`，OpenAI 图像 API 槽位 1、掩码 `sk-proj-...crkA`。每批保留母图、生成回执和离线复验脚本。

| 对局资源 | 接入依据与画面 | 导出 |
| --- | --- | ---: |
| [青玉护体环形成](../assets/effects/spring-jade-shield-activation-v1/README.md) | `pickup.item = shield`。青玉弧出现、合拢、扣合，接原持盾图 | 4 |
| [放泡落位波纹](../assets/effects/spring-bubble-placement-pulse-v1/README.md) | `bubble-placed`。四张贴地波纹围在原糖泡外侧 | 4 |
| [推箱火列](../assets/effects/spring-box-fire-row-v1/README.md) | `fire-row` 与地火格。点燃、升焰、维持、收尾合计 850 毫秒 | 4 |
| [受击、获救、返场](../assets/effects/spring-player-event-motion-v1/README.md) | 三个现有提示各三相，保持 230／470／540 毫秒及原显示位移 | 9 |
| [抢包山目标提示](../assets/effects/spring-bun-objective-cues-v1/README.md) | 取得、掉落、夺回、送达各有不同剪影 | 4 |
| [箱体位移尾迹](../assets/effects/spring-box-movement-v1/README.md) | `box-pushed`／`box-shot` 的非零四向位移。终点格用于箱体 | 4 |
| [道具拾取提示](../assets/effects/spring-item-pickup-cues-v1/README.md) | `pickup.item` 的针、容量、威力、速度四种提示 | 4 |

| 动态界面 | 接入依据与画面 | 导出 |
| --- | --- | ---: |
| [准备与取消准备](../assets/ui/spring-readiness-motion-v1/README.md) | 现有玩家准备状态确认反馈，保留原图标静态终帧 | 6 |
| [探险波次提示](../assets/ui/spring-wave-banner-motion-v1/README.md) | `wave` 依已有波次与数量绘制文字，展开牌面和静态版共享正文区 | 3 |
| [胜、平、负结算徽章](../assets/ui/spring-result-crest-motion-v1/README.md) | 三种原结算结果各有四相入场，终帧逐像素匹配原徽章 | 12 |
| [连接恢复指示](../assets/ui/spring-reconnect-motion-v1/README.md) | 现有重连提示可循环，恢复为单次反馈，并提供静态图 | 7 |
| [全局提示条](../assets/ui/spring-toast-ornament-motion-v1/README.md) | 现有 `toast(text)` 的九宫格底板，两端花结变化，正文区像素一致 | 3 |

阶段验收覆盖透明、哈希、图集重切、APNG 时序及各资源的实际显示尺寸。持盾、获救和返场检查了角色叠放，火列检查了安全间隔，界面动效检查了正文遮挡及静态回退。正式画面、设备显示和接入后时序待目验。整款仍有角色与装备动作、地图与怪物全态、其余原生界面和整体设备终验。 [春节美术总账](SPRING_FESTIVAL_UI_20261130.md)
