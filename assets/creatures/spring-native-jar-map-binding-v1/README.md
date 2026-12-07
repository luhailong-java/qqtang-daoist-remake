# 1603 赤陶罐妖原生绑定

固定版 1603 中，赤陶罐妖 `30005` 的六条记录原来都使用 `ImageID=69`。1602 的 `30000` 和 `30001` 还共用此编号。指定客户端的 1603 配置现在仅将这六个外观字段改为私有角色 `86`。原生加载链读取外观号后按十进制角色号打开对应配置。固定地图中的脚本、位置、战斗参数和原来的角色 `69` 衣层保留。 [同版图像号取证](../spring-native-cloudhorn-rhino-role85-v1/imageid-evidence.json) · [原生角色查找路径](../spring-native-npc-world-route-audit-v1/README.md)

私有布层 `28601` 包含 6 帧静立、24 帧四向行走和 8 帧倒地。站立、行走和倒地保持原生帧窗、偏移及重复关系。倒地末段按原有窗口收束为碎陶。 [原生逐帧预览](../spring-native-jar-cloth-motion-v1/native-contact.png) · [图层路径和安装回执](installation-receipt.json)

`prepare.py --check` 核对冻结配置和原创图层。加 `--verify-source` 可从同版归档复验全部 49 张探险配置、六个替换字段和私有路径是否重名。安装脚本从用户指定客户端的本地数据生成等长修改，仓库只留修改依据、角色文件和原创图层。隔离测试复验了原生试装、重复安装、模拟写入故障的回退及精确还原。 [隔离回退证据](fixture-receipt.json) · [同版配置读取格式](https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/internal/game/mapdata/adventure_data.go#L19-L51)

此批安装读回覆盖该角色原生存在的三条动作路径。对局里的生成、受击状态回退、动作切换和实际播放速度仍待实机核对。
