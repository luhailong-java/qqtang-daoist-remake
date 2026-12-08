# 玉雾双筒四向动作

商城 1556 使用同编号[玉雾双筒库存原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-022.png)。筒体、中央扣饰、尾雾和两侧翼板独立安放，侧向显示近筒，双筒正背各有天线和翼板。站立和行走各 24 帧。 [四向站立](preview/stand.png) · [四向行走](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像及非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴与播放待整包验收。 [实际帧文件](manifest.json) · [画稿与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack42-twin-cylinders-v1/prepare.py --check --fixture
```
