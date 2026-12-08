# 孙二娘原生四向站走

将项目母稿中的朱绳、发髻、青衣与赤腰带画进孙二娘四向的发层、头饰、脸、衣身和鞋靴。站立四方向各一帧，行走每方向六个帧位，共 10 条路径、140 个有效帧位。随转向调整绳扣位置，下摆和足底随步相摆动。

保留固定客户端的动作与原生窗口、偏移、透明编码、复帧和镜像。固定包和现有装配包副本均通过原生解码、安装、重装及逐字节恢复。角色换装叠放和节拍待实机验收。 [四向预览](native-contact.png) · [角色配置和图层](routing-evidence.json) · [安装清单](sun-er-niang-live-v1/manifest.json) · [隔离回执](sun-er-niang-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sun-er-niang-native-locomotion-v1/prepare.py --check --fixture
```
