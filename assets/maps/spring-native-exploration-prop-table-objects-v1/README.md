# 探险地图原生站立资源

收录 16207 条纹遮篷摊位、16216 立式冰块和 16222 裂纹石块的同编号原创画稿。原生窗口分别为 90×81、40×57 和 40×57。编码读回保留了原始帧头和位置偏移，Alpha ≥8 和 ≥32 的边界都与源帧一致。五张原生探险地图第 1 层共核对 109 个原始锚点。[原生尺寸预览](native-contact.png) · [帧和地图几何](source-geometry.json)

固定客户端的站立分支按编号查出目录 16 对应的 `exploration`，得到 `elem207_stand.img`、`elem216_stand.img` 和 `elem222_stand.img`。三条路径分别在原生索引中唯一存在，二进制属性和地图层数据与放置记录相符。

`python -B assets/maps/spring-native-exploration-prop-table-objects-v1/prepare.py --check` 使用存档几何和原创稿校验产物。加 `--verify-source` 可复核固定客户端的查找指令和打包历史，加 `--verify-client-maps <目录>` 可检查客户端地图字节。资源接入与实机画面验收由整批交付处理。
