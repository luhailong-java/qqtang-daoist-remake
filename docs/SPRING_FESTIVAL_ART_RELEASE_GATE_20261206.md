# 《灵葫大作战》美术交付与上线核查 · 2026-12-06

整款美术仍待上线验收。以下记录截至本次检查的素材、安装和运行证据。

## 本次补齐

| 交付内容 | 复验结果 |
| --- | --- |
| [赵云四向救援针](../assets/characters/classics-zhao-yun-needle-escape-v1/README.md) | 四个方向各两张透明姿势。针尖朝向、悬浮位置、缩略剪影、图集和四组回放通过素材复验 |
| [孙悟空四向踢泡](../assets/characters/classics-sun-wukong-soccer-kick-v1/README.md) | 四向单帧、支撑足和糖泡接触点，图集及离线回放可重建 |
| [放泡、救援、用针三张教程图](../assets/native-client-ui/spring-tutorial-bubble-art-v1/README.md) | 每张 640×480，在 320×240 缩小检查，图上无嵌字，说明文案记录在清单 |
| [16005 岩块](../assets/maps/spring-exploration-boulder-16005-v1/README.md) | 四个源帧窗口，首帧保留原有原创岩块，另有三张新变体 |
| [17025 山力符](../assets/maps/spring-strength-seal-17025-v1/README.md) | 保留三张原创符印，按三个带正负偏移的窗口导出 |
| [17027 赤焰面具](../assets/maps/spring-flame-ritual-skull-v1/README.md) | 原创三相，金铜面具、支架与底脚位置连续 |
| [17028 电纹法器](../assets/maps/spring-electric-ritual-skull-v1/README.md) | 原创三相，共用法器主体，按三个不同窗口导出 |

## 地图多帧覆盖

原候选索引核对了 38 项和 202 个源帧位，仍保留历史记录。下表七项的离线导出全部可复验，合计补齐 24 个源帧位。现有素材覆盖这份源清单中的 45 项、226 个记录帧位。记录帧位包含别名和源文件中的空位置。 [历史候选索引](../assets/maps/animation-candidates-index.json)

| 元素 | 帧位 | 当前证据 |
| --- | --- | --- |
| 16005 | 4 | 离线；地图索引无此编号的放置 |
| 17024 | 3 | 离线，蓝焰法器 [交付说明](../assets/maps/spring-blue-ritual-brazier-v1/README.md) |
| 17025 | 3 | 离线；索引记录了矿洞及城镇共三个地图文件 |
| 17026 | 4 | 朱红五芒印已装包并读回，保留一组原始帧别名 [读回](native-spring-seal26-installation-20261206.json) |
| 17027 | 3 | 离线；地图索引无此编号的放置 |
| 17028 | 3 | 离线；地图索引无此编号的放置 |
| 17029 | 4 | 离线，青色五芒印保留一组原始帧别名 [交付说明](../assets/maps/spring-cyan-five-point-seal-v1/README.md) |

将原生安装记录与上述 45 项的候选资源路径按完整路径匹配，19 项、120 个记录帧位有静态安装读回。地图查找、触发、合成锚点、时序、比例和实机画面仍需检查。三批联合读回覆盖 4,609 个图形资源的 6,973 个非空帧位。该计数适用于记录覆盖的原生安装文件。 [原生联合读回](native-spring-seal26-installation-20261206.json)

## 独立预览与上线验收

独立预览包的 271 个声明文件均存在，共 45,741,839 字节。205 个栅格文件均可解码，包含 3 个逐帧检查的 APNG。发布清单 SHA-256 为 `f7e40012a473d37016c82d4d41e57f0a26fc100e63474d6c07d47675752a89c7`。已有本地建房、入席、准备和启动的功能记录。桌面和触屏实机画面等待验收。 [独立版范围](INDEPENDENT_BUILD_SCOPE.md) · [运行装配记录](SPRING_FESTIVAL_RUNTIME_ART_20261206.md)

原创春节启动影片已装入原生目录并完成字节读回，实际播放及启动衔接待实机验收。 [启动影片回执](native-spring-intro-installation-20261206.json)

- **角色与装备**。补齐真实客户端的完整动作、方向、部件合成和默认装备挂点证据。林冲原生站姿仍需证实专用腿层和长枪默认图层，头颈衔接也有待复审。 [林冲站姿回读](CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.md)
- **怪物和世界物件**。现有原创素材覆盖了部分独立版行为。原生怪物账中的 97 个条目仍需逐项核定模型、状态、方向和正式时序，并据此完成原生全态。 [怪物源记录](../assets/maps/exploration/creatures/motion-contract/entity-motion-contract.json) · [原生覆盖历史](native-art-coverage-20261129.md)
- **原生教程、字体与界面**。四张缩略图已装并读回。三份教程已有回放地图和时钟取证，实际回放图层和其余消息语义待查。12 像素字库候选由 Noto Sans CJK SC 重栅格化，随附 OFL，仍待安装。20 个语义待确认的私用码位暂用自绘缺字框。其余原生页面、长文字、界面状态及目标分辨率待实机检查。 [教程取证与安装](SPRING_FESTIVAL_NATIVE_TUTORIAL_AND_SEAL_20261206.md) · [字库候选](../assets/native-client-ui/spring-gbk12-font-v1/README.md) · [界面总账](SPRING_FESTIVAL_UI_20261130.md)
- **整包交付**。仓库当前提供原生资源候选和本地独立预览。正式客户端装配、发行目标上的运行和用户对画风、实速、界面效果的验收仍需记录。对外发布前确认发行包仅含授权资产。 [原生来源记录](QQTANG_REFERENCE_SOURCE.md)
