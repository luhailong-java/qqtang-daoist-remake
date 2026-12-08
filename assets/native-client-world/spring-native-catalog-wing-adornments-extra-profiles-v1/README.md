# 彩羽、蝶翼和飞行挂件四向动作

九件商城翼饰覆盖四向站立和行走，共 18 条原生路径、432 个非空帧位。按同编号原创画稿拆配侧翼、双翼和双筒。 [实际原画与用途](ORIGINAL_ART.md) · [四向叠放 1](preview/01.png) · [四向叠放 2](preview/02.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机穿戴和节拍待整包验收。3006 的发光翼和 3942 的双旗有原生方向待画，1556 双筒目验发现侧面比例失真，待拆成筒体、吊带及尾焰分别装配。 [安装清单](manifest.json) · [逐帧与待补证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-extra-profiles-v1/prepare.py --check --fixture
```
