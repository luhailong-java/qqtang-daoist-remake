# 《灵葫大作战》春节运行装配与原生启动回读

## 原生启动

用户的 `QQTang-Local/runtime/client-patched/QQT2.wmv` 已装入原创春节影片。安装前核对原片 SHA-256 及 `Client.exe` 的固定哈希，保留原片，再原子替换影片。安装后实际读出的字节与仓内成片相同。隔离目录完成了安装、重复安装和恢复原片三次复验。 [成片与安装说明](../assets/native-client-ui/spring-launch-intro-v1/README.md) · [用户目录安装回执](native-spring-intro-installation-20261206.json)

影片规格为 640 × 480、24 fps、WMV2。独立解码记录为 1,603 帧。原生播放、启动衔接和用户目验待补记录。 [编码与回放证据](../assets/native-client-ui/spring-launch-intro-v1/encoding-receipt.json)

## 独立预览

| 入口 | 本轮接入 |
| --- | --- |
| 百灯会与房间 | 六种已有玩法徽章。随邀约、筛选及房间实际玩法选图 |
| 红蓝切队与成员名单 | 红蓝队徽、选中标记、房主、已准备、待准备。保留 `aria-pressed`、文字标签与现有席位权限 |
| 对局地图预览 | 载入、完成、失败三态；失败继续提供原重试操作 |
| 顶栏 | SSE 已连接或恢复中提示，以及当前声音状态。设置弹窗切换声音时也刷新顶栏 |
| 结算 | 按现有胜、平、负数据播放一次徽章 APNG。系统减少动态效果或浏览器不支持 APNG 时用原徽章静图 |

盘龙铜灯兽从春灯道场合作探险第三波的实际 `wave` 事件开始播放四张登场画稿。动画持续 540 毫秒，随后回到同地轴的原站姿。离线以原有事件时钟核对了 0、110、220、400、540 毫秒的选帧边界和普通怪的回退。 [首领入场与逐图参考](../assets/creatures/spring-festival-boss-arrival-v1/README.md)

构建后的可移包为 271 个文件。对新增 19 张 PNG 和 3 张 APNG 逐一请求实际发布包的 HTTP 路径，核对 MIME 和字节。用真实房间服务执行创建、入席、准备和启动，并验证状态到图标的模板绑定。回执范围为本地 HTTP 和模板验证，桌面、触屏及用户实际画面待验。

[六玩法画稿](../assets/ui/spring-mode-badges-v1/README.md) · [切队](../assets/ui/spring-room-team-choice-v1/README.md) · [成员准备](../assets/ui/spring-player-readiness-v1/README.md) · [地图状态](../assets/ui/spring-map-preview-states-v1/README.md) · [联网三态](../assets/ui/spring-network-states-v1/README.md) · [声音](../assets/ui/spring-sound-toggle-v1/README.md) · [结算帧序](../assets/ui/spring-result-crest-motion-v1/README.md)

原生教程媒体、字体、可见原生界面剩余表面、角色与装扮全动作、其余地图和怪物，以及正式客户端和目标设备的实机验收仍待完成。 [整款美术总账](SPRING_FESTIVAL_UI_20261130.md)
