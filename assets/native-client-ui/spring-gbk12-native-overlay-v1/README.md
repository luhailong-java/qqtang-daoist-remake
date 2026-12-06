# 灵葫春灯原生 12 像素字库安装包

将已绘制的春灯字库装入固定 QQTang-Local v1.3.4 的 `res/GBK12.bmp`。字库采用 2304×1548、1 位黑白 BMP，白色为字形掩码，黑色为透明采样。单字节进位 6 像素，双字节进位 12 像素。20 个尚无语义确认的私用码位显示自绘缺字框。 [字库画稿与授权](../spring-gbk12-font-v1/README.md) · [固定位图和程序哈希](install-plan.json)

隔离夹具从哈希固定的发行包读取 `Client.exe`、两个 GFX 模块和原位图。已验证两个模块都含目标路径，以及 GFX.dll 的五段字格索引、位置和掩码。夹具逐字节验证安装、重复安装和恢复，并拒绝未知位图、变更的渲染器和缺少原图备份的恢复。 [隔离安装回执](fixture-receipt.json)

指定原生客户端已装入新字库，安装和重复执行都通过字节读回。保留了哈希一致的原位图备份。登录、昵称、房间和结算的实际显示仍待验收。 [实际安装回执](installation-receipt.json)

## 复验

从仓库根目录运行。第一条命令核对已提交文件和掩码。第二条命令使用本机已固定的发行包，重跑完整隔离夹具并比对回执。

```powershell
python -B assets/native-client-ui/spring-gbk12-native-overlay-v1/prepare.py --check
python -B assets/native-client-ui/spring-gbk12-native-overlay-v1/prepare.py --check --fixture
```

需要重建位图时，用 Pillow 13.0.0 和 FreeType 2.14.3 的 Python 解释器在第二条命令后加 `--font <固定 Sans2.004 OTF 路径>`。原始客户端程序、原字库和 OTF 都不随安装包分发。重栅格化字库随附 SIL OFL 1.1。 [许可正文](../spring-gbk12-font-v1/OFL-Noto-Sans-CJK.txt)

## 安装操作

确认 `Client.exe` 已关闭。默认命令只读检查。追加 `--apply` 安装，`--restore` 从同一目录绑定的保留原图恢复。备份在本仓库 Git 忽略的 `.artifacts/native-client-ui-backup/spring-gbk12-native-overlay-v1` 下。

```powershell
python -B assets/native-client-ui/spring-gbk12-native-overlay-v1/install.py --client-root <client-patched>
```
