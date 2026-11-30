# 原生本地登录背景 · 云灯驿

新版取自《灵葫大作战》自己的春节庭院母图。画面保留葫芦小铺、暖红灯笼、云山和石坛，左侧给原生界面的前景内容留出较清淡的天空。以母图像素坐标 `(592, 1)–(1772, 886)` 裁出 1180×885 的区域，再等比采样为 800×600。该批仅用于本地客户端的兼容替换。

- [登录背景回读 PNG](../assets/native-client-ui/spring-festival-entry-v1/decoded/ui__selSect__bg_login-00.png)
- [上一版自有画稿与本批对照](../assets/native-client-ui/spring-festival-entry-v1/contacts/old-new.png)
- [替换文件与交付清单](../assets/native-client-ui/spring-festival-entry-v1/manifest.json)
- [源格式合同](../assets/native-client-ui/spring-festival-entry-v1/source-contract.json)
- [逐图片来源](../assets/native-client-ui/spring-festival-entry-v1/reference-inputs.json)
- [独立回读数据](../assets/native-client-ui/spring-festival-entry-v1/readback.json)

## 参考图

### 本地登录背景 `ui/selSect/bg_login.img` 及其直接回读 PNG

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/courtyard/master-v1.png` 提供全部新画面像素。直接使用该画稿裁切与采样。
- `F:/work/image/designs/spring-beast-ui-20261124/screens/01-activity-main.png` 用于看朱砂、暖金和梅花的春节风格。项目内同字节快照为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/references/spring-beast-ui-activity.png`。
- 母图生成时也使用 `E:/work/qqtang-daoist-remake/assets/qqtang-world-v2.png` 作为手绘笔触与环境明暗的参照。
- `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/ui__selSect__bg_login-00.png` 用于核对此前自有版本的画面密度和位置。

### 旧新对照 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-entry-v1/contacts/old-new.png`

- 左图为 `E:/work/qqtang-daoist-remake/assets/native-client-ui/login-v1/decoded/ui__selSect__bg_login-00.png`。
- 右图为 `E:/work/qqtang-daoist-remake/assets/native-client-ui/spring-festival-entry-v1/decoded/ui__selSect__bg_login-00.png`。

## 格式与回读

固定的社区样本 ZIP 和既有源合同提供目标路径和容器结构。导出的本地松散资源含一帧，画布为 800×600，挂点为 `[0, 0]`。输出的 68 字节非像素头与固定样本逐字节相同。独立解码核对了全部 480,000 个 RGB565 像素，确认新画面全不透明。原容器的像素和透明度数据均未参与新画面。

首次生成用 `python scripts/build-native-spring-festival-entry.py`，无写入复验用 `python scripts/build-native-spring-festival-entry.py --check`。该脚本输出工程内替换成果。2026-11-30 用统一图片安装器写入用户下载目录，并静态回读了全部 4,604 个安装资源。与上一包相比，唯一更新的是这张松散登录底图。客户端实机显示与用户视觉验收仍待进行。 [实际目录回执](native-client-installation-20261130-spring.json) · [隔离安装复现与恢复记录](native-ui-install-fixture-20261130-spring.json)
