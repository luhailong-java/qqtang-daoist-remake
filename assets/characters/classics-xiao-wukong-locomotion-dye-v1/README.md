# 孙悟空与小乔的原生站走染色层

孙悟空的金饰、鬓发和衣纹，小乔的发饰、双髻、衣摆和靴边分别接入四向站立及行走的染色层。保留孙悟空冠上的明亮金饰和耳部肤色。小乔的粉色饰边沿着原有衣层配准，独立脸谱保留原色。 [原色、局部染层与示例叠放](native-contact.png)

孙悟空 Role3 登记了帽、发、衣三类路径。小乔 Role5 还登记了腿层。共 14 条原生路径、196 个有效帧位。输出保存原生 RGB565 和透明度格式、四方向位置、帧窗、偏移和重复帧。逐帧读回检查可见染色像素均位于配对彩色素材的同坐标材质。 [原生路由与彩色原画](routing-evidence.json)

固定包与指定客户端装配包的隔离副本均通过预检、试装、重装和逐字节恢复。对照表用示例色展示叠放，客户端实际选色、与换装附件的交叠和播放节奏待实机验收。 [固定包隔离回执](xiao-wukong-locomotion-dye-stock-v1/fixture-receipt.json) · [装配包隔离回执](xiao-wukong-locomotion-dye-active-v1/fixture-receipt.json)

```powershell
python -B assets/characters/classics-xiao-wukong-locomotion-dye-v1/prepare.py --check --fixture
```
