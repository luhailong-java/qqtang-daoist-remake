# 铁扇公主原生四向站走染色

Role22 的 `12201` 具有发层与衣层的四条原生站走 `_m.img`，共 56 帧。脸部和鞋靴的站走染色路径在固定包中均无对应文件。发层的金冠与原来的玉饰，服装中的金边和扇柄均保留彩色原画。 [原生登记及缺项](routing-evidence.json) · [原色站走](../classics-iron-fan-native-locomotion-v1/README.md)

发层只染浅棕发丝和朱穗，衣层只染朱色和象牙色绢料。正面及两侧的绿扇连同金扇骨在衣层窗口中绘制。背向仍使用背襟和绿缘，按各自的实际原生画窗配准。累计检查彩色层中 1,725 个金饰像素和 3,435 个青绿色像素，均无染色叠加。56 帧在选定材质外的染色像素为 0，解码后灰度的 RGB 通道最大差值为 6。 [四向原色与示例染色](native-contact.png)

固定包和孙二娘染色后的 `376c1ca6` 指定客户端快照均通过隔离安装、逐图读回、重复安装和逐字节恢复。正式染料、装备层级及换装效果待实机验收。 [固定包夹具](iron-fan-role22-dye-stock-v1/fixture-receipt.json) · [客户端快照夹具](iron-fan-role22-dye-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-iron-fan-native-locomotion-dye-v1/prepare.py --check --fixture
```
