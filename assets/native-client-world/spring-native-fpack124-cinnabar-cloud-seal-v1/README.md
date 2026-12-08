# 朱砂云印四向动作

商城 3007 用同编号[金印朱幡原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-081.png)的中心云印绘制四枚印扣，辅以朱砂描环、云纹刻线和发光软边。侧向将阵环收成窄椭圆，正背展开为金色四扣和透明内环。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云的两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机触发和播放待整包验收。 [安装与帧图路径](manifest.json) · [画稿及逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack124-cinnabar-cloud-seal-v1/prepare.py --check --fixture
```
