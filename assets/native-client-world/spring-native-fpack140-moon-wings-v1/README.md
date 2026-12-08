# 玉月羽翼四向动作

商城 3821 使用同编号[金环白羽画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-096.png)。将羽面和金环玉珠分别装配，侧向只露一片近翼，正背有成对羽翼与低挂金环。合翼时保留半透明边羽。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机穿戴与播放待整包验收。 [实际逐帧图及清单](manifest.json) · [原画和叠放证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack140-moon-wings-v1/prepare.py --check --fixture
```
