# 火羽、霜羽与水珠翼饰四向动作

八件原创翼饰覆盖四向站立和行走，共 16 条原生路径、384 个非空帧位。根据同编号原画装配近侧单翼和正背双翼。2291 的玉金蝉翼和 2294 的水珠雪翎分别从各自单翼绘画配成一对。 [实际原画和帧用途](ORIGINAL_ART.md) · [原生叠放 1](preview/01.png) · [原生叠放 2](preview/02.png)

保留原生方向、透明度、偏移、复帧、东西镜像关系与非像素数据。关羽和赵云的原生叠放两个透明度档位面部遮盖面积均未增加。隔离读回、重复试装及逐字节恢复通过。实机穿戴与播放待整包对局验收。 [安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-panels-v1/prepare.py --check --fixture
```
