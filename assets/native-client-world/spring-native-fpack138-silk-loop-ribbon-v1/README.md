# 金柄彩绸四向动作

商城 3765 以[同编号金柄彩绸画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-094.png)作为实际 ImageGen 参考，补画[透明双视角](silk-ribbon-directional-source.png)。左右格分别用于侧向与正背，按原生转向节拍分开安放上、下圈绸面和金柄。 [实际参考图、提示词及输出 SHA](source-provenance.json)

站立和行走各 24 帧，保留原生画布、挂点、复帧、东西镜像和非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机飘动待整包验收。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png) · [逐帧实际路径](manifest.json) · [画稿和校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack138-silk-loop-ribbon-v1/prepare.py --check --fixture
```
