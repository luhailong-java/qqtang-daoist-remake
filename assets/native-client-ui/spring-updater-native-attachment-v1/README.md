# 原生更新窗口底图装配

固定版更新器的升级窗口使用对话框资源 `[5, 102, 2052]`。窗口收到 `WM_ERASEBKGND` 时，在背景绘制函数中通过 `LoadBitmapA` 读取位图 130，再通过 `BitBlt` 从原点 `(0, 0)` 将底图绘制到窗口客户区。已将原有原创底图装配到位图资源 `[2, 130, 2052]` 的像素区，在隔离样本中逐字节读回。 [原生窗口和装配证据](receipt.json) · [原创底图与控件预留](../spring-updater-banner-v1/README.md)

画布为 486 × 305。隔离样本的文件长度、位图头、尾部填充和像素区外所有字节均与固定原版一致，放回旧像素后恢复原文件哈希。此目录交付原创像素资源的装配程序和回执。窗口实际显示、进度状态和缩放后的文字可读性待实机验收。

指定客户端的更新器已装入原创底图并通过重复安装与哈希读回。 [指定客户端读回](installation-receipt.json)

默认从固定归档读取源资源；若已有指定版本，可用 `--source-executable` 直接读取。需要生成隔离样本时，可另给一个尚不存在的 `--candidate-output` 文件路径。

```powershell
python -B assets/native-client-ui/spring-updater-native-attachment-v1/prepare.py --check
```

安装仅面向经过 SHA-256 核对的 `QQTLiveUpdate.exe` 和配套 `Client.exe`。先退出更新器。安装动作在 `.artifacts/native-client-ui-backup/spring-updater-native-attachment-v1` 保留原文件及回执，并通过原子替换写入单个目标。重复安装和恢复均通过隔离验证。 [安装与恢复回执](transaction-fixture-receipt.json)

```powershell
python -B assets/native-client-ui/spring-updater-native-attachment-v1/install.py --fixture --check
python -B assets/native-client-ui/spring-updater-native-attachment-v1/install.py --client-root $clientRoot --verify-client
python -B assets/native-client-ui/spring-updater-native-attachment-v1/install.py --client-root $clientRoot --apply
python -B assets/native-client-ui/spring-updater-native-attachment-v1/install.py --client-root $clientRoot --restore
```
