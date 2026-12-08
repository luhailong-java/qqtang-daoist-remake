# 铜环玉钳四向动作

商城 1768 的两套角度以[同编号铜环玉钳原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-037.png)作为实际 ImageGen 参考。初稿经同一原画和初稿本身再次修订成[由四关节组成的透明双格](bronze-clamps-corrected-source.png)。以左格配侧向、右格配正背，分别安放上、下铜臂及玉钳。 [实际参考路径、两次完整提示词和 SHA](source-provenance.json)

站立和行走各 24 帧，保持原生画布、偏移、复帧、东西镜像及非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、重复应用、读回与逐字节恢复通过。实机穿戴与节拍待整包验收。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png) · [实际资源与帧图](manifest.json) · [画稿及校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack60-jade-clamps-v1/prepare.py --check --fixture
```
