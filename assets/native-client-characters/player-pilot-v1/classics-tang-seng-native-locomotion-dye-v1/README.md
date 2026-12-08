# 唐僧四向站走的局部染色

固定包的 Role6 只登记发冠、袈裟和僧卷三层的站走 `_m.img` 路径，共六条图形资源、84 个非空帧位。脸与鞋靴的四条站走染色路径在固定包和客户端快照均缺文件。僧卷使用客户端双层格式器的资源类别 25。 [原生路由与缺项](routing-evidence.json) · [对应彩色图稿](../classics-tang-seng-native-locomotion-v1/README.md)

染色范围包括正面和两侧僧冠的象牙色布面、背面暖红冠布、袈裟红布和僧卷红色护边。金饰、玉扣、朱册、卷纸、面部和鞋靴保留彩色原画。使用两层各自的原生窗口偏移映射。所有 84 帧的染色像素均位于允许的材质范围，解码后灰度通道最大差值为 5。各方向的画窗、复用关系与原有镜像配对已复核。 [四向原色与示例染色](native-contact.png)

固定包和武松染色后的客户端快照均通过隔离安装、图形路径读回、重复安装及精确还原。本批示例使用项目色盘，正式染料颜色、装扮叠层和对局表现待实机验收。 [固定包夹具](tang-role6-dye-stock-v1/fixture-receipt.json) · [客户端快照夹具](tang-role6-dye-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-tang-seng-native-locomotion-dye-v1/prepare.py --check --fixture
```
