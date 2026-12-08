# 玉手绸带四向动作

商城 2631 使用同编号[玉手卷绸画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-069.png)。分开配准玉手与卷绸，侧向显示近侧绸带，正背展开独立左右绸带和金扣。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽和赵云两个透明度档位下面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机穿戴和节拍待整包验收。 [实际帧路径](manifest.json) · [原画与逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack99-jade-hand-ribbons-v1/prepare.py --check --fixture
```
