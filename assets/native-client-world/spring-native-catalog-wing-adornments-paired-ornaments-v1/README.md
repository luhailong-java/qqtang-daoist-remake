# 绸带、彩翼与珠帘四向动作

四件商城背部挂饰，共 8 条原生路径、192 个非空帧位。冰翎挂珠翼分别处理站立和行走的两套实际原生帧，其他款保留各自的挂点与相位。 [实际原画与用途](ORIGINAL_ART.md) · [四向叠放](preview/01.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴和节拍待整包验收。1768、3837、4182 目验需拆分零件重画，4570 的北向轮廓保留待补。 [安装清单](manifest.json) · [逐帧与待补证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-paired-ornaments-v1/prepare.py --check --fixture
```
