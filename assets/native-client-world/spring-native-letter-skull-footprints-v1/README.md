# 心意字印与玉骨小印

心意字印以金色字形和暖红心形做三枚印记。玉骨小印以象牙色和玉绿勾出两枚骨印。两款各覆盖四向站立和行走，每个方向含六拍淡出，共四条原生路径、96 个非空帧位。 [逐帧预览](native-contact.png) · [淡出预览](native-fade.png)

两款印记沿用对应原生组件的帧窗、偏移和透明度变化。字形在角色转向时保持可读。原始注册、原画来源与每帧位置可独立核对。指定客户端安装、读回及重装已通过，隔离副本可逐字节恢复原始四条路径。实际脚印触发与消散节奏待实机验收。 [原生几何](source-geometry.json) · [隔离回执](letter-skull-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-letter-skull-footprints-v1/prepare.py --check --verify-source --fixture
```
