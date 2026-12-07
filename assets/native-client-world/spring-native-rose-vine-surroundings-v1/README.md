# 蔷薇环绕与翠蔓环绕

蔷薇环绕的红花和玉叶靠近足底摆动，翠蔓环绕的枝条轻旋，给角色面部留出开口。分别核对物品 1547 与 4537 的实际原生类别 ear 和资源号 15、59，共四条站立与行走路径、96 个非空帧位。 [四向角色叠放](native-contact.png) · [蔷薇原画](rose/master.png) · [翠蔓原画](vine/master.png)

保留 RGB565 加透明度与 BGRA 两种原生格式。按林冲、关羽和赵云的实际站走图层逐帧核对面部遮挡，翠蔓细化前景枝条避免新增面部覆盖。指定客户端已验证装配和重装。隔离副本可逐字节恢复，组合换装的实际画面和播放节奏待实机验收。 [原生几何与图层证据](source-geometry.json) · [隔离回执](rose-vine-surroundings-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-rose-vine-surroundings-v1/prepare.py --check --verify-source --fixture
```
