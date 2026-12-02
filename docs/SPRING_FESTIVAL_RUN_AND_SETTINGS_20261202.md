# 春节跑姿与设置界面

本批共接入 20 张独立版运行 PNG。 [四向站姿与跑姿对照](../assets/characters/classics-independent-run-v1/stand-and-stride.png) · [音量与退出按钮尺寸对照](../assets/ui/spring-festival-settings-v1/slider/settings-proofs.png) · [提示条运行图](../assets/ui/spring-festival-settings-v1/toast/plate.png)

| 接入范围 | 运行方式及检查 |
| --- | --- |
| 关羽、林冲、孙悟空、赵云 | 每位四向各一张带原有兵器和服饰的道家 Q 版跑姿。16 帧均为 256×256 RGBA，沿用脚底 `[128, 224]`。单格移动由独立版对局确认后，按移动方向显示跑姿最多 150 ms，之后回到方向站姿。 |
| 系统设置音量 | 已接入金云头滑轨和玉葫芦钮，可用键盘、鼠标和触屏控制。控件独立保留焦点、按下和禁用样式，触控高度 44 CSS 像素。 |
| 离开房间确认 | 朱砂漆面按钮用于确认弹窗，文字由程序绘制。画稿使用九切，支持悬停、按下和键盘焦点。 |
| 全局提示 | 深玉梅花提示条用于声音切换、试穿保存和对局反馈等现有消息。窄屏对局中提示条放在触控区上方，底部位置计入安全区。 |

## 参考图

- 16 张跑姿与对照图使用本项目原创人物母稿，逐张列出绝对路径、对应方向和生成附件。 [跑姿逐图表](../assets/characters/classics-independent-run-v1/REFERENCE_IMAGES.md)
- 音量和退出画稿共用一张透明母图。提示条有独立母图。生成输入与导出路径见逐图记录。 [轨道和金玉钮](../assets/ui/spring-festival-settings-v1/slider/REFERENCE_IMAGES.md) · [退出按钮](../assets/ui/spring-festival-settings-v1/danger/REFERENCE_IMAGES.md) · [全局提示条](../assets/ui/spring-festival-settings-v1/toast/REFERENCE_IMAGES.md)

## 启动与验收范围

独立启动器会重新构建当前运行包。下载目录内 `灵葫大作战-独立春节版.lnk` 已核对指向该脚本。原生 `QQTang-Launcher.exe` 有自己的客户端和资源包，当前原生包回读见既有安装回执。 [独立启动器](../启动灵葫大作战.cmd) · [原生安装回执](native-client-installation-20261130-spring-dialog.json)

独立包构建通过，共 203 个文件，96 项自动测试通过。无界面浏览器功能检查覆盖 1280×900 桌面流程和 390×844 窄屏对局。音量滑块的 Home 和方向键可更新百分比，实际加载两张滑块图。窄屏对局的消息提示与触控区实测分离，退出确认采用朱砂按钮，赵云向右移动时 Canvas 实际读取对应跑姿。程序核验也覆盖另外三位角色的四个方向、通用锚点、PNG 哈希及跑姿时限。

本批须由用户继续审看画风和步态。完整跑步周期需要补左右脚交替、接触和腾空帧。受击、困泡、胜负、动作挂点、其余人物和地图全态，以及原生运行和手游实机仍在制作与验收范围。 [整体美术清单](SPRING_FESTIVAL_UI_20261130.md)
