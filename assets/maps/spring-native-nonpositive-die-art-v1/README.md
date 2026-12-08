# 常青树与珊瑚金器的备用破坏帧

田野常青树 `6008` 绘制树干裂开、叶冠分离、碎叶落地三相。水域珊瑚金器 `5026` 绘制金壳开裂、珊瑚脱落、碎片入水及余浪四相。两张透明原画分别以项目已有的站立原画作为实际生成参考。 [常青树原画](6008/break-master.png) · [生成记录](6008/break-master.png.generation.json) · [珊瑚金器原画](5026/break-master.png) · [生成记录](5026/break-master.png.generation.json)

七帧均在原生 RGB565／A5 画窗内导出，保留画布、帧顺序、偏移和复帧关系。已目验两组原生预览，并只读确认指定客户端中的两条旧素材与固定源包逐字节一致。隔离夹具验证新素材的安装、读回、重复应用和逐字节恢复，原包的其余 3,480 条资源保持。 [原生帧预览](native-contact.png) · [装配清单](manifest.json) · [逐帧配准](render-evidence.json) · [隔离回执](fixture-receipt.json)

两件图元现行登记的 `LifeTime` 均为 `-1`。这批是独立备用美术，保留现行地图和资源调度方式。 [注册与固定源契约](source-contract.json)

```powershell
python -B assets/maps/spring-native-nonpositive-die-art-v1/prepare.py --check --fixture
```
