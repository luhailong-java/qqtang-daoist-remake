# 孙悟空和赵云的等待与机关反应

孙悟空等待时侧看、抬拳和收势，踩到机关时缩腿弹起，落地压低重心。赵云等待时调整握枪和披风，踩到机关时提膝，收枪落地。两位角色分别接入彩色和灰阶的等待、机关反应，共八条原生衣层路径、142 个非空帧位。

| 角色 | 等待逐帧 | 机关反应逐帧 | 灰阶逐帧 |
| --- | --- | --- | --- |
| 孙悟空 10301 | [等待](sun-wukong/wait/contact.png) | [机关反应](sun-wukong/trigger/contact.png) | [等待](sun-wukong/wait-gray/contact.png) · [机关反应](sun-wukong/trigger-gray/contact.png) |
| 赵云 10401 | [等待](zhao-yun/wait/contact.png) | [机关反应](zhao-yun/trigger/contact.png) | [等待](zhao-yun/wait-gray/contact.png) · [机关反应](zhao-yun/trigger-gray/contact.png) |

原画按各帧窗等比缩放，以原生帧的足底或腾空落点定位，保留武器和其他轮廓。各情境保留独立的原生复帧、偏移、图像模式和存储格式。目录内的 APNG 以每帧 125 毫秒供逐帧预览，客户端的实际播放时序待实机验收。 [原生路由](routing-evidence.json) · [固定包隔离回执](sun-zhao-wait-stock-v1/fixture-receipt.json) · [装配包隔离回执](sun-zhao-wait-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

[孙悟空等待原画](sun-wukong/wait-master.png) · [孙悟空机关反应原画](sun-wukong/trigger-master.png) · [赵云等待原画](zhao-yun/wait-master.png) · [赵云机关反应原画](zhao-yun/trigger-master.png)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-sun-zhao-native-wait-v1/prepare.py --check --fixture
```
