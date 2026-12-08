# 王者短礼袍四向动作

商城 4571 的短礼袍使用同编号[朱绒礼袍画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-137.png)。画稿的金葫芦云纹用于背面，奶白毛领、金绦和两片袍襟按真实侧面与敞开正面装配。 [站立叠放](preview/stand.png) · [行走叠放](preview/walk.png)

站立 4 帧，行走 24 帧。两套原生容器分别装配，保留 100×100 画布、4 向、32 位像素模式、偏移、复帧、镜像和所有非像素数据。关羽和赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴和动作待整包对局验收。 [安装及实际帧文件](manifest.json) · [原画与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack183-court-robe-v1/prepare.py --check --fixture
```
