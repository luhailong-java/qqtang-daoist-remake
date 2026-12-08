# 金龙风管四向动作

商城 4182 的[同编号金龙风管画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-114.png)作为实际 ImageGen 参考，补画[透明侧向和正背源图](dragon-wind-horn-directional-source.png)。侧向保留窄管、近侧护片与龙纹，正背分别配准两片甲翼、中央龙饰及玉坠。 [实际参考图、提示词及输出 SHA](source-provenance.json)

站立和行走各 24 帧，保留原生画布、偏移、复帧、东西镜像及非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴和节拍待整包验收。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png) · [逐帧资源路径](manifest.json) · [画稿与校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack160-dragon-wind-horn-v1/prepare.py --check --fixture
```
