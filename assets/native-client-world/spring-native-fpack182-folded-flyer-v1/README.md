# 玉灯飞具四向动作

商城 4570 使用同编号[玉灯飞具原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-136.png)。近侧显露灯筒和翼缘，北向展开时分配两侧机械臂的浅斜轮廓。站立和行走各 24 帧，共 2 条原生路径。 [四向站立叠放](preview/stand.png) · [四向行走叠放](preview/walk.png)

保留原生画布、帧偏移、复帧、东西镜像及非像素数据。关羽和赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴节拍待整包验收。 [实际帧路径](manifest.json) · [画稿和逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack182-folded-flyer-v1/prepare.py --check --fixture
```
