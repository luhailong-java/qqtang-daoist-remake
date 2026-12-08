# 玉枝锦袍与夜羽肩披的原生四向站走

玉枝锦袍补绘左右向层叠玉叶、玉扣前襟和绣花后领。夜羽肩披有独立翻领、宝石扣、暗羽排布和金边下摆。行走使用原生复帧及镜向，枝叶和下摆随各拍调整。 [玉枝站立](4565/stand-contact.png) · [玉枝行走](4565/walk-contact.png) · [夜羽站立](4642/stand-contact.png) · [夜羽行走](4642/walk-contact.png)

两件各 4 个站立方向和 24 个行走帧位，共 4 条原生 BGRA 资源、56 个非空位。按原生位置叠合角色，验证可见面部、衣身覆盖、首拍复用和实际边界。隔离安装、重复安装及逐字节恢复通过，客户端走动和换装待实机验收。 [逐帧证据](render-evidence.json) · [隔离回执](brocade-and-night-feather-loose-v1/fixture-receipt.json) · [安装清单](brocade-and-night-feather-loose-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-brocade-and-night-feather-v1/prepare.py --check --fixture
```
