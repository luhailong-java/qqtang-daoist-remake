# 玉柄银剑与金弧四向动作

商城 2528 的银刃、雕金护手和玉柄分别保留。内置 ImageGen 以同编号商城分件画作实际参考，绘制银剑的正面与窄侧视图。站走帧根据角色朝向独立定角。双股金弧独立绘制，随六拍依次聚起、展开和变淡。 [同编号原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-062.png) · [实际双视图](silver-sword-orthographic-source.png) · [来源记录](source-provenance.json)

站立和行走分别保留四向共 24 帧、偏移、原生复帧与东西镜像。关羽、赵云两档面部覆盖面积均未超过原生容许值。隔离安装、重复应用、读回和字节级回滚通过。实机穿戴与播放待整包验收。 [站立叠放](preview/stand.png) · [行走叠放](preview/walk.png) · [实际资源及逐图](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack92-silver-sword-aura-v1/prepare.py --check --fixture
```
