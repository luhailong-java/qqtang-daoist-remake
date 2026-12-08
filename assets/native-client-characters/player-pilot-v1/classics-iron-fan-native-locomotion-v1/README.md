# 铁扇公主原生四向站走

发层包含双髻、金冠和朱穗，衣层画入玉色扇面、金扇骨与扇柄，按四向和步相轻摆。角色登记了发、脸、衣、靴四种专属层，共 8 条路径、112 个有效帧位。衣层窗口内合成扇子与衣袖。

指定客户端的编译角色定义与固定源的站走层号逐项一致。原生画布、帧窗、偏移、复帧与左右镜像通过隔离核验。保留共用头、身、脚路径。 [原创预览](native-contact.png) · [图层和来源](routing-evidence.json) · [固定包试装](tie-shan-gong-zhu-stock-v1/fixture-receipt.json) · [安装清单](tie-shan-gong-zhu-live-v1/manifest.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-iron-fan-native-locomotion-v1/prepare.py --check --fixture
```
