# 春节版原生区域选择面板

此版对应 `object/ui/selSect/dlg_selserver.img`。区域选择题牌改为玉牌浮雕，左上添梅花，右下添朱砂如意结。暖金和纸绢沿用本项目界面，名单底保留低对比玉纹。

## 成图与参考图

原生帧和静态 PNG 来自同一张画布。[原生资源](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/patch/object/ui/selSect/dlg_selserver.img) · [解码成图](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/decoded/dlg_selserver-00.png) · [逐图来源和哈希](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/reference-inputs.json)

这张成图直接装配了五张项目原创资源，无新增图像模型调用。

| 实际输入绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-frame.png` | 纸绢窗框与暖金转角 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-title.png` | 玉石题牌和暖金浮雕 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/jade-primary.png` | 取样名单底的低对比玉纹 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/plum-blossom.png` | 左上角春节梅花 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/knot.png` | 右下角朱砂如意结 |

实际打开的视觉参考如下。用户参考快照和同套画风样张用于核对材质与装饰密度。两张上游清单保留原始生成所附的参考图。[纸绢玉石来源](E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/manifest.json) · [春节资源来源](E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/manifest.json)

| 参考图绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` | 用户组队界面的标题层级、玉石与暖金。快照原件在 `F:/work/image/designs/team-ui-v2/team-ui-v2.png` |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/tooltip-paper.png` | 用户提示框的细纸纹、内缘和留白。快照原件在 `F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png` |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/references/spring-beast-ui-activity.png` | 用户春节活动图的朱砂点缀和装饰密度。快照原件在 `F:/work/image/designs/spring-beast-ui-20261124/screens/01-activity-main.png` |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png` | 与本项目春节画面的纸绢、金边和朱砂比例对照 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/master-v1.png` | 与本项目同套春节饰件的比例和线厚对照 |
| `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/object__ui__selSect__dlg_selserver-00.png` | 旧自有画面的原生位置、名单留白和标题可读性的对照，亦为评审拼图左图 |

两张 1:1 对照拼图均以旧自有成图为左图，以同一张新解码成图为右图。上面的绝对路径列举了两张拼图各自的全部成员。[浅底对照拼图](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/contacts/old-new-light.png) · [深底对照拼图](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/contacts/old-new-dark.png)

## 静态核验

- 原生容器为 229 × 331，Mode 8 单帧，帧偏移 `[0, 0]`。源包由固定 ZIP 及索引核对，68 字节非像素头逐字节一致，冻结解码器与独立 BGRA 回读都与合成 RGBA 逐像素一致。
- 保留关闭、确认、滚动条和名单首行的静态矩形。浅色参考字在名单和滚动区域内的最低背景对比度为 7.824:1，取样范围 `[28, 57, 204, 260]`。坐标采用左、上、右、下，右和下为开区间。
- 运行 `python -B scripts/build-native-spring-festival-server-picker.py --check` 可重复核对候选文件。登录后的实际控件叠放、滚动和用户画面验收仍待实机确认。[源契约](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/source-contract.json) · [回读记录](E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-server-picker-v1/readback.json)

2026-11-30 已将这条替换写入用户下载目录。隔离副本通过重复安装、两次回读和逐字节恢复。实际目录按统一清单回读，Client.exe 保持原哈希。 [隔离安装回执](native-ui-install-fixture-20261130-spring-picker.json) · [实际目录回执](native-client-installation-20261130-spring-picker.json)
