# 赤金蝠翼四向动作

商城 2530 使用同编号[赤金蝠翼原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-064.png)。明确分配近翼、远翼和折翼的半透明翼缘，三拍收合相位独立配准。站立和行走各 24 帧。 [四向站立](preview/stand.png) · [四向行走](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过。实机穿戴与节拍待整包验收。 [实际帧文件](manifest.json) · [画稿与原生帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack94-lacquer-bat-wing-v1/prepare.py --check --fixture
```
