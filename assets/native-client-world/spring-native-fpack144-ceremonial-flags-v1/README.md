# 金铃双旗四向动作

商城 3942 使用同编号[金铃仪旗原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-099.png)。两片旗布、金纹旗杆和下垂红绦随四向变化，北向收合一拍独立配准旗缘。站立和行走各 24 帧。 [四向站立叠放](preview/stand.png) · [四向行走叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过，实机穿戴和节拍待整包验收。 [实际逐帧资源](manifest.json) · [画稿与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack144-ceremonial-flags-v1/prepare.py --check --fixture
```
