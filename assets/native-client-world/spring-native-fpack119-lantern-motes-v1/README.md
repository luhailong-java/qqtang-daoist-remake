# 紫焰灯羽四向动作

商城 3006 使用同编号[紫焰双翼原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-080.png)。左右紫羽分别安放，青色灯点单独沿原生相位漂动，侧视时保留近侧羽翼和各层光点。站立、行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽和赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机羽翼大小和播放待整包验收。 [实际逐帧路径](manifest.json) · [画稿与校验明细](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack119-lantern-motes-v1/prepare.py --check --fixture
```
