# 彩翎与漆翼四向动作

七件在售翼饰覆盖四向站立和行走，共 14 条原生路径、336 个非空帧位。各款分别注册近翼和正背翼面。 [实际原画](ORIGINAL_ART.md) · [叠放预览 1](preview/01.png) · [叠放预览 2](preview/02.png)

保留原生偏移、复帧、东西镜像和非像素数据。关羽、赵云在原生装配层顺序下，两档透明度的面部遮盖面积均未增加。隔离试装、重复应用和逐字节恢复通过。实机穿戴和节拍待整包验收。赤焰蝠翼 2530 和金羽圆翼 4086 的侧向仍需要独立重画。 [安装清单](manifest.json) · [装配与待补证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-lacquer-v1/prepare.py --check --fixture
```
