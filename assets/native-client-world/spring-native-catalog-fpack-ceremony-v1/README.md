# 仪仗挂饰四向动作

六件在售 `fpack` 挂饰覆盖四向站立和行走，共 12 条原生路径、288 个非空帧位。从同编号原创画稿保留仪仗挂件的纹样、色彩、弓弦、翎羽和流苏。 [逐图原画与用途](ORIGINAL_ART.md) · [四向叠放](preview/01.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽和赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴与节拍待整包对局验收。1559、2528、2529、3764、3765 需要另补正背或近侧角度及遮挡。 [安装清单](manifest.json) · [逐帧与待补证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-fpack-ceremony-v1/prepare.py --check --fixture
```
