# 金环和云灵的四向环绕动画

金环使用三个分层转动的暖金环、青玉内缘和亮点，按朝向及六个步态帧位摆动。云灵复用同编号的项目商品母图，将两团灵体、卷尾与散落的小露珠按原生帧窗收放。两款共 4 条站走路径、96 个帧位。

以角色面部和衣层的实际叠放约束校验透明度、偏移、复帧和东西镜像。隔离应用、重复安装和恢复均通过。对局装备触发与实际播放节拍待实机验收。 [金环逐帧](4562/native-contact.png) · [云灵逐帧](4641/native-contact.png) · [原画与叠放证据](render-evidence.json) · [安装清单](halos-and-wisps-loose-transaction-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-golden-halos-and-wisps-v1/prepare.py --check --fixture
```
