# 青金翎环四向动作

商城 4140 使用同编号[青金翎翼原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-104.png)。以单翼原画配出近侧实羽和远侧折羽。由侧向到正背时，分开装配青金羽面、卷梢和半透明叠羽。站立与行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像与非像素数据。关羽、赵云的两档面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过。实机穿戴与节拍待整包验收。 [实际资源与帧图路径](manifest.json) · [画稿与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack149-jade-feather-v1/prepare.py --check --fixture
```
