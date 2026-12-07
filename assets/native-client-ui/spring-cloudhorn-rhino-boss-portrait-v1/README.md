# 云角玉犀首领面板头像

1606 关的云角玉犀 `NPCID 30014` 有一条 `IsBoss=1`、`ImageID 85` 的固定关卡记录。原版 `GetPVEBossInfo` 以 `IsBoss` 筛选，`uiGame.ui_InitPVEBoss` 将返回的 `m_iImageID` 填进 `object/ui/room/char/icon_%d.img`，再把路径交给首领头像的 `Win_SetImg`。固定包 UI 模块中只有这个加载点使用数字头像格式，其余房间和队员头像从各自角色别名表取值。1603 关的六只赤陶罐妖全部为 `IsBoss=0`。 [原生字段取证](../../creatures/spring-native-cloudhorn-rhino-role85-v1/imageid-evidence.json) · [原版界面加载路由](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/client/native/docs/adventure.md#L59-L69)

新头像使用已有的原创云角玉犀站姿，裁出耳、云纹、独角和眼睛，以 55 像素重读。保留现役金边深绿底框、完整 Alpha 平面和原生 DIMG 非像素字节。源档和现役前序都是单方向、单帧、55 × 55、原点 `(0, 0)`，其压缩载荷各只有一个同址索引项。 [55 与 110 像素对照](portrait-review.png) · [资源清单](manifest.json)

指定客户端的原生索引已改为新头像并完成字节读回。隔离验证了首次安装、重复安装与精确还原。 [安装读回](installation-receipt.json)

在仓库根目录运行以下命令复验固定包、候选字节和逐像素回读。加上 `--verify-active-before <客户端目录>` 可核对当前 packed 前序与登记的已批准头像是否一致。此批次记录为静态复验，面板实际触发仍待对局验收。

```powershell
python -B assets/native-client-ui/spring-cloudhorn-rhino-boss-portrait-v1/prepare.py --check --verify-source
```
