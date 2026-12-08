# 云猫金杖四向动作

商城 2534 使用同编号[云猫金杖画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-068.png)。云猫杖身独立保留轮廓，散开的星光另按真实挂点绘制，保持猫脸与人物脸在背向叠放时仍能辨认。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机穿戴待整包验收。 [实际帧路径](manifest.json) · [原画与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack98-cat-cloud-wand-v1/prepare.py --check --fixture
```
