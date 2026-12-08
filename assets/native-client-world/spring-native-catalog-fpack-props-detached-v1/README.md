# 铜镜、宝珠与玩偶四向动作

三件挂件覆盖四向站立和行走，共 6 条原生路径、144 个非空帧位。铜镜的蓝晕、赤珠的两处珠体、抱心布熊的飞心和闪光分别按真实挂点装配。 [逐图原画与用途](ORIGINAL_ART.md) · [四向原生叠放](preview/01.png)

保留原生画布、偏移、复帧、东西镜像与非像素数据。关羽和赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机吊挂动作待整包对局验收。3766 球拍北向穿过面部区域，需继续调整球拍网和羽球的位置。 [安装清单](manifest.json) · [装配与待补记录](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-fpack-props-detached-v1/prepare.py --check --fixture
```
