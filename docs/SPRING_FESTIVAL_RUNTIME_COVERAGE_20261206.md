# 春节独立版对局美术装配

独立预览包通过现有房间和比赛入口加载这批原创画稿。发行清单共 454 个文件，其中 365 张 PNG 与 APNG 已从实际成包的 HTTP 路径读回并核对字节与 MIME 类型。脚本仅测试本地独立版。 [运行文件逐项清单](../release-file-list.json)

| 运行入口 | 装配与图稿 |
| --- | --- |
| 四位常用角色 | 关羽、林冲、孙悟空、赵云的四向跑步和放泡共 32 条轨道、112 个帧位。跑步按已登记的着地与腾空帧取样，放泡使用对局确认的朝向，脚底锚点统一为 `(128,224)`。 [逐帧文件与来源](../assets/characters/classics-battle-motion-timelines-v1/README.md) |
| 放泡、天降、踢泡、糖泡裂开 | 以落位格、滚动泡体或获救角色定位。泡体读秒保留在最上层。 [放泡](../assets/effects/spring-bubble-placement-pulse-v1/README.md) · [天降](../assets/effects/spring-sky-bubble-landing-v1/README.md) · [踢泡](../assets/effects/spring-bubble-kick-trails-v1/README.md) · [碎泡](../assets/effects/spring-bubble-break-v1/README.md) |
| 危险格和推箱 | 云焰与地火跟随对局的危险格时钟，云焰余烬占最后 120 毫秒。礼匣破坏按旧格脚底叠放，移动尾迹在礼匣终点前结束。 [云焰](../assets/effects/spring-cloudfire-burst-v1/README.md) · [地火](../assets/effects/spring-box-fire-row-v1/README.md) · [破箱](../assets/maps/spring-festival-gift-crate-break-v1/README.md) · [推箱](../assets/effects/spring-box-movement-v1/README.md) |
| 受击、获救、返场、拾取和抢包山 | 显示实际对局事件对应的画稿。青玉护盾在取得时形成，在实际抵消一次伤害时破裂。 [角色事件](../assets/effects/spring-player-event-motion-v1/README.md) · [拾取](../assets/effects/spring-item-pickup-cues-v1/README.md) · [包子事件](../assets/effects/spring-bun-objective-cues-v1/README.md) · [护盾形成](../assets/effects/spring-jade-shield-activation-v1/README.md) · [护盾破裂](../assets/effects/spring-jade-shield-break-v1/README.md) |
| 合作探险 | 按实际波次更新背板、徽章和刷怪数量。团子灯灵、盘龙铜灯兽各接入四套共 16 帧，用于走动、接触、受击、败退。首领登场动作先播。 [波次](../assets/ui/spring-wave-banner-motion-v1/README.md) · [普通怪与首领画稿](../assets/creatures/spring-festival-v1/manifest.json) · [怪物时序和帧路径](../src/render-battle-art.js) |
| 房间和全局反馈 | 根据服务器确认的准备、取消准备、房主交接，以及连接恢复和提示内容，选用已作的 19 张图。减少动态效果首选适用静帧。 [准备](../assets/ui/spring-readiness-motion-v1/README.md) · [房主交接](../assets/ui/spring-room-host-handoff-v1/README.md) · [连接](../assets/ui/spring-reconnect-motion-v1/README.md) · [提示条](../assets/ui/spring-toast-ornament-motion-v1/README.md) |

对局阶段仍以服务器发来的状态决定输入、碰撞和伤害。画面使用原有站姿和静态图作为加载失败时的回退。自动验证覆盖伤害时钟、角色触地锚点、动作帧界限、护盾真正消耗、准备状态及房主交接。

原生客户端的实际操作画面、桌面与触屏设备的可读性、字体私用码位、全角色装备动作、剩余地图和原生探险怪物绑定仍列入全量上线验收。 [原生接入记录](SPRING_FESTIVAL_NATIVE_INTEGRATION_20261206.md) · [怪物绑定输入](../assets/creatures/spring-native-npc-binding-inputs-v1/README.md)
