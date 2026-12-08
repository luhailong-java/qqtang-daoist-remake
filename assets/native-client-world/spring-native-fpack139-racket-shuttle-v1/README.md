# 红柄金拍与羽球四向动作

商城 3766 使用同编号[金边球拍与羽球画稿](../../native-client-ui/fpack-extra-v1/painted-cells/class-095.png)。从画稿分离金色拍框和羽球，调整近侧拍网透视。正背视角分别连接拍框与朱漆握柄，羽球保留独立可见位置。站立和行走各 24 帧。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png)

保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用及逐字节恢复通过。实机穿戴和播放待整包验收。 [逐帧实际路径](manifest.json) · [画稿与校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack139-racket-shuttle-v1/prepare.py --check --fixture
```
