# 蝠翼、叶翼和珠饰翼的四向动作

七件原创翼饰覆盖四向站立和行走，共 14 条原生路径、336 个非空帧位。各款根据已安装的同编号原画制作近侧翼面、双翼和转向动作。赤铜蝠翼与金脉春叶翼以各自的单翅原画组成正背双翼。 [实际原画和对局用途](ORIGINAL_ART.md) · [原生叠放 1](preview/01.png) · [原生叠放 2](preview/02.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。两角色逐帧叠放在两档透明度下面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机穿戴和节拍待整包对局验收。 [安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-surfaces-v1/prepare.py --check --fixture
```
