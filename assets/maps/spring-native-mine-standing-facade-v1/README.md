# 矿洞入口门楼

`pve06_8` 的七张原创门楼图元覆盖原始第 1 层七处锚点、80 个有符号占地格与 12 段相邻格边。中央拱门、石壁、两侧石台和青焰立柱使用同编号原创画稿。门楼右侧的原空列保留。 [原生尺寸门楼预览](native-contact.png) · [锚点、接点与原生透明范围](source-geometry.json)

4079、4082 和 4084 在墙体或平石带内横向展开，拱门、墙柱或青焰等装饰保留其画稿比例。窄边补色只取对应原创画稿的附近像素，已将两处浅色石道交界的补色对齐到相邻石面。所有资源保留原始 68 字节 DIMG 帧头、偏移及逐像素透明度。 [逐图复验记录](render-evidence.json) · [安装清单](manifest.json)

在仓库根目录运行 `python -B assets/maps/spring-native-mine-standing-facade-v1/prepare.py --check` 可逐字节复验。附加 `--verify-source` 可读取固定参考包，附加 `--verify-client <目录>` 可核对实际地图与七条原生封包记录。预览按原格位排出门楼层，地图运行画面待实机验收。
