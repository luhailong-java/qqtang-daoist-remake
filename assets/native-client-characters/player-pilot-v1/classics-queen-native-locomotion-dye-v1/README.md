# 女儿国国王四向站走的局部染色

固定包在 Role19 的 `11901` 站走服装银行中提供发层、衣身和鞋靴的六条 `_m.img` 路径，共 84 个非空帧。凤冠及面部的四条站走染色路径均无文件。 [原生登记](routing-evidence.json) · [对应原色站走](../classics-queen-native-locomotion-v1/README.md)

发层只将半透明染色投到浅棕发丝和粉绸发带，袍身限定在粉绢，靴子限定在深浅青色缎面。凤冠、脸部、花钿、玉扣、青玉如意和金边沿用各自原色。按彩色和染色层的实际坐标偏移逐帧配准。84 帧在所选材质范围外均无染色像素，解码后灰度的 RGB 通道最大差值为 6。原生画窗、原有镜像和复帧关系通过校验。 [四向原色与示例染色](native-contact.png)

固定包和扈三娘彩层安装后的 `c26a51f8` 客户端快照均通过隔离安装、逐资源读回、重复安装和逐字节恢复。实际换装及染色效果待实机验收。 [固定包夹具](queen-role19-dye-stock-v1/fixture-receipt.json) · [客户端快照夹具](queen-role19-dye-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-queen-native-locomotion-dye-v1/prepare.py --check --fixture
```
