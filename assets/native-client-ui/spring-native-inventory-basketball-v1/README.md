# 丹星纪念球原生商城与库存图标

补齐物品 3767「08纪念·篮球」的原生图标 `res/uiRes/icon/eye/eye12.img`。原生 UI 直接通过 `MyExecFile` 加载 `object/itemCFG.py` 和 `object/commodityCFG.py`，两份版本 848 配置都登记为 `eye/12`。商城商品列表、库存列表、商城刷新以及玩家交易读取登记中的类别和资源号，拼接该路径。固定来源和指定客户端的索引都缺该图，指定客户端的散文件安装位也在取证时为空。 [逐指令路径证据](source-registration.json)

使用项目已绘制的「丹星纪念球」透明画稿。相邻眼饰提供 56×53 声明画布、46×45 帧、(5,4) 偏移和 RGB565 加透明度的格式；缩放后的球体为 42×41。最终 IMG 重新解码后检查了浅底、深底及原生尺寸下的球缝和金色花纹。 [原生回读预览](native-contact.png) · [资源与哈希](manifest.json)

这一张按动态库存图标额外计数。启动核验的 4,210 张固定清单与 VNET 标签本来不含它，安装后原生 UI 共读回 4,212 张原创图像。 [启动界面图像清单](../spring-native-ui-launch-census-v1/README.md)

复验需要 Python 3.11+、Pillow、`.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip` 和 [项目原画](../../items/eye-adornments/icons/3767-commemorative-red-basketball.png)。现有项目工具如下。

- `assets/native-client-ui/spring-native-shop-vnet-tab-v1/prepare.py` 和 `scripts/read-legacy-ui-constants.py` 读取原生界面指令。
- `assets/maps/spring-native-production-motion-v1/prepare.py`、`scripts/native-ui-format.py` 和 `scripts/inspect-reference-dimg.py` 读取索引并重编码图像。
- `assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py` 提供指定客户端主程序哈希。

在仓库根目录执行隔离复验。

```powershell
python -B assets/native-client-ui/spring-native-inventory-basketball-v1/prepare.py --check --verify-source --fixture
```

以下命令用于指定客户端的装配、核验与回滚。

```powershell
python -B assets/native-client-ui/spring-native-inventory-basketball-v1/prepare.py --client-root $clientRoot --apply
python -B assets/native-client-ui/spring-native-inventory-basketball-v1/prepare.py --client-root $clientRoot --verify-installed
python -B assets/native-client-ui/spring-native-inventory-basketball-v1/prepare.py --client-root $clientRoot --restore
```

回滚恢复该路径原来的缺失状态。临时目录验证了安装和回滚均可重复执行，且会保留占据该位置的其他内容。指定客户端已通过安装、重装和逐字节读回。商城或交易服务返回 3767 后的客户端画面仍待实机验收。 [隔离安装和回滚](fixture-receipt.json) · [指定客户端读回](installation-receipt.json)
