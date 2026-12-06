# 碧息补给原生待机

独立对局道具 62 使用已制作的碧息气瓶 26 待机动作。固定原始 `object.pkg` 与 `object.idx` 取证后，分别解包 `object/item/item26_stand.img` 和 `object/item/item62_stand.img`，两份原始 DIMG 全文件逐字节相同。两个对局 ID 保留各自的资源路径与现有玩法规则。

复用已装入的原创气瓶 DIMG 和七份回读 PNG。保留七个非空位置、五个独立闪烁相位、两组重复位 `2/6`、`3/5` 和逐帧原生偏移。当前批次沿用 26 的画法和占位范围，未重新生图。来源与既有气瓶的局限详见[原创待机交付](../../../docs/NATIVE_READY_WORLD_20261116.md)和[碧息补给复用记录](../../items/battlefield/reuse/62-from-26.json)。

在仓库根目录运行 `python -B assets/native-client-world/spring-native-equipment-alias-v1/prepare.py --check` 核对原创 DIMG 和 RGBA 回读。具有固定原始包时可加 `--verify-source` 重验原始两份文件。动作速度和实际战场观感由用户在客户端验收。

已装入指定原生客户端并读回七个帧位。 [安装回执](installation-receipt.json)
