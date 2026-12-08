# 金桂羽翼四向动作

商城 4086 使用同编号[金玉叶翼画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-103.png)。展开时保留叶羽与金玉花扣，收拢拍将近处的实羽与半透明折叶分别装配。站立和行走各 24 帧。 [四向站立](preview/stand.png) · [四向行走](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过，实机穿戴与节拍待整包验收。 [实际帧路径](manifest.json) · [原画及逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack148-laurel-wings-v1/prepare.py --check --fixture
```
