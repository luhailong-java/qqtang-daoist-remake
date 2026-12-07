# 孙悟空与赵云原生退场和落败动作

孙悟空与赵云的退场、结算落败各读取独立的衣层路径。四条路径共保留 16 个帧位，各走原生首帧、收帧、首帧、收帧的顺序。闭眼收势与起帧沿用两名角色已绘制的原创结算画面。赵云的第二动作相保留原生向下 1 像素的窗口变化。 [两倍原生像素预览](preview.png) · [衣层路由与独占消费者](routing-evidence.json)

原画在透明状态下等比缩放到 73 或 76 像素画布。保留 DIMG 非像素内容、带符号偏移、帧窗和重复关系，四个唯一画面在 Alpha 8 下完整置于原生帧窗内。 [孙悟空原画及来源](../../../characters/classics-result-poses-v1/sun-wukong/REFERENCE_IMAGES.md) · [赵云原画及来源](../../../characters/classics-result-poses-v1/zhao-yun/REFERENCE_IMAGES.md)

原包与装配包隔离副本均完成预检、装配、解包、原位重装和字节级恢复。四条路径已装入指定客户端并逐帧读回。原生实机需核对退场触发、播放节拍及结算画面衔接。 [固定原包回执](sun-zhao-defeat-stock-v1/fixture-receipt.json) · [装配包回执](sun-zhao-defeat-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-native-defeats-v1/prepare.py --check --fixture
python -B assets/native-client-characters/player-pilot-v1/classics-native-defeats-v1/prepare.py --check --fixture --base-data $verifiedSnapshotData
```
