# 田园蓝顶宝箱与驿牌

田园蓝顶宝箱 6015 使用同编号的原创画稿，校准到原生 44×68 帧窗，保留原有帧头、偏移和贴地位置。驿牌 14007 与矿洞驿牌 4007 的源 DIMG 字节完全一致，两条独立路径原本也复用同一张原创画稿。14007 因此复用已核实的原创 4007 安装数据，并保留自己的地图注册偏移。16 张地图的原始摆放均按实际客户端文件校验。 [原生图像预览](native-contact.png) · [原图和摆放证据](source-geometry.json)

在仓库根目录运行 `python -B assets/maps/spring-native-selector-unlock-objects-v1/prepare.py --check` 可离线复验。附加 `--verify-source` 可再次核对固定源包，附加 `--verify-client-maps <目录>` 可核对实际客户端地图文件。地图运行画面仍待实机验收。
