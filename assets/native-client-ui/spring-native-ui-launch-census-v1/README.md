# 原生界面图像与启动美术核验

指定客户端的 4,210 个原生界面图像均与已选原创资源的 SHA-256 一致，其中 772 个从 `object.pkg` 解包读回，3,438 个为散文件。清单包含 4,205 个 DIMG、2 个 TGA、2 个 GIF 和 1 个原生光标动画。回执另列 13 份界面脚本数据。 [回执](receipt.json) · [逐路径哈希表](graphics.tsv)

另有两张原创图接入固定包中缺失的已登记路径。VNET 专区使用普通和选中两态标签，物品 3767 使用商城、库存和交易共用的篮球图标。与固定清单的 4,210 张合计读回 4,212 张。 [商城 VNET 路由及装配回执](../spring-native-shop-vnet-tab-v1/README.md) · [篮球图标路由及装配回执](../spring-native-inventory-basketball-v1/README.md)

剩余八条条件路径另有逐项取证。登录验证图 `res/verify.bmp` 出现时，核验只读其文件头并单独计为运行时生成文件。隐藏模板、方向变体和临时文件仍按各自路径检查，指南和婚礼界面的切换顺序待实机验收。 [条件路径核验](../spring-native-ui-conditional-literals-v1/README.md)

加载 SWF、启动 WMV、玉葫芦 ICO 和 12 像素字体单独核对。实读客户端使用含 15 个历史字形增补的字体。复验同时识别上一版原创字体，输出会标明实读版本。回执中的九个完整路径在固定源和指定客户端均无同名图像，逐项记录了模板、隐藏状态、带正式变体的路径或仍待查的图像来源。三份教程 QBV 的回放记录有单独证据。 [教程回放取证](../../../docs/SPRING_FESTIVAL_NATIVE_TUTORIAL_AND_SEAL_20261206.md)

在仓库根目录执行离线复验。Python 读取回执、冻结表格及 `passiveAssets` 列出的图像和回执。表格按规范路径排序，每行登记原生路径拼写、存储位置、格式、来源 SHA-256 和原创 SHA-256。

```powershell
python -B assets/native-client-ui/spring-native-ui-launch-census-v1/prepare.py --check
```

指定客户端读回额外使用 Pillow、`scripts/native-ui-format.py` 和 `scripts/inspect-reference-dimg.py`，核对所有图像、启动资源和缺失路径。客户端进程中的界面显示和用户画面验收仍待记录。

```powershell
python -B assets/native-client-ui/spring-native-ui-launch-census-v1/prepare.py --check --verify-client $clientRoot
```

持有完整源清单与合包清单时，可以重新计算表格和缺失声明。默认使用回执内 `sourceCensus` 与 `selectedAuthoredBundle` 对应的仓库位置，也可通过 `--source-census` 和 `--authored-bundle` 指定两份哈希一致的文件。

```powershell
python -B assets/native-client-ui/spring-native-ui-launch-census-v1/prepare.py --verify-source
```
