# 春节对局受击、救援与名单状态

独立版增加 12 张运行 PNG，共 243 个打包文件。 [受击姿势对照](../assets/characters/classics-independent-hurt-v1/preview.png) · [对局事件特效](../assets/effects/spring-festival-player-events-v1/preview.png) · [名单尺寸预览](../assets/ui/spring-festival-battle-status-v1/scale-preview.png)

| 新交付 | 显示范围 | 实际参考图 |
| --- | --- | --- |
| 关羽、林冲、孙悟空、赵云受击图 | 当对局实际判定角色受击并且仍在场时，显示一张近正面后仰姿态，沿用脚底锚点。随后恢复原本方向或跑姿。 | [四张姿势逐图参考](../assets/characters/classics-independent-hurt-v1/REFERENCE_IMAGES.md) |
| 朱砂受击、分裂泡壁、玉云返场 | 各自对应 `damage`、`rescued` 和 `respawn` 事件，随游戏时间消退。受击、获救、返场分别在事件后 230、470、540 毫秒内显示，获救与返场中心留空。 | [三个事件特效逐图参考](../assets/effects/spring-festival-player-events-v1/REFERENCE_IMAGES.md) |
| 在场、被困、待复活、离场、携包 | 对局成员名单按现有状态选择图标。原有可读中文随状态显示。 | [五个状态逐图参考](../assets/ui/spring-festival-battle-status-v1/REFERENCE_IMAGES.md) |

243 文件构建通过，98 项自动测试通过。390 像素视口的真实冒险走格和放泡触发赵云受击，Canvas 绘制受击图和朱砂特效，并解码在场图。双玩家乱斗实际触发被困、等待复活和回场，核对名单图标、困泡倒计时与返场云。救援的选择、时限与透明度已通过自动绘制测试，其实际对局画面仍待目验。

本批先交付能在玩法中验证的单相位姿势和界面反馈。玩家目验应检查受击时兵器和脚底是否明显跳出、获救泡壁是否盖住表情、名单五种图标是否能在小屏快速辨认。四向受击过渡、困泡入场和出场完整流程、角色胜负动作、原生 UI 与资源、其他地图全态、装扮、音频和手游实机仍有缺项。 [整体美术清单](SPRING_FESTIVAL_UI_20261130.md)
