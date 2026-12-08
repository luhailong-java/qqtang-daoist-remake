# 商城单体挂件四向动作

八件在售挂件覆盖四向站立和行走，共 16 条原生路径、384 个非空帧位。按同编号库存母图处理小猪挂件、弓、花枝、旗面、扇面和运动套件的实际侧缘、正背轮廓及挂点。 [实际原画与对局用途](ORIGINAL_ART.md) · [原生叠放 1](preview/01.png) · [原生叠放 2](preview/02.png)

保留原生画布、偏移、复帧、东西镜像及非像素数据。关羽和赵云叠放的两档面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过。实机穿戴与节拍待整包对局验收。2173、2290、2388、3766 的镜面、灯体、玩偶和球拍仍需补避免遮脸的方向画稿。 [安装清单](manifest.json) · [逐帧与待补证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-fpack-props-v1/prepare.py --check --fixture
```
