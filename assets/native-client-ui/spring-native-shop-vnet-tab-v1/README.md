# 商城 VNET 专区选项卡

商城初始化在登录类型 `1` 或 `2` 时选中 VNET 专区，其他登录类型隐藏这个控件。原有控件继承商城货币按钮的普通和选中状态，声明的绘制位置为 `[438, 0, 95, 23]`。新资源使用项目原创玉边按钮及清晰的「VNET专区」字样，输出两帧 32 位 DIMG。 [原生状态对照](native-contact.png) · [路由与帧格式](source-registration.json)

灯亮的金边标记选中状态，两帧保留透明边角和原生零偏移。配方仅添加声明原路径 `object/ui/shop/rad_VNet.img`，不会覆盖同名的其他内容。固定归档、目标客户端的商城脚本、既有货币标签和隔离安装／还原均通过静态检查。VNET 登录和商城实机显示待验收。 [导出清单](manifest.json) · [隔离回执](fixture-receipt.json)

指定客户端已在原路径装入普通和选中状态，重复安装及字节读回通过。 [指定客户端回执](installation-receipt.json)

```powershell
python -B assets/native-client-ui/spring-native-shop-vnet-tab-v1/prepare.py --check --fixture
python -B assets/native-client-ui/spring-native-shop-vnet-tab-v1/prepare.py --check --verify-source --client-root $clientRoot
```
