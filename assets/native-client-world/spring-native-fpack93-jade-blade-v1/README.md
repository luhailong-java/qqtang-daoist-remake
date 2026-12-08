# 青玉仪剑四向动作

商城 2529 使用同编号[青玉仪剑原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-063.png)。分别配准四向原生斜挂角度与柄端，独立绘制低亮度金光，保留青玉剑面与金云柄纹。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽和赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过。实机穿戴和动作待整包验收。 [实际帧文件](manifest.json) · [画稿与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack93-jade-blade-v1/prepare.py --check --fixture
```
