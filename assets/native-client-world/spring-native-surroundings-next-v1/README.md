# 八款春节坐驾原生站走

八套美术使用同编号原创库存原画。舟、座驾和车厢的侧视从同件已绘部件重新组合，进退视角分别安排舟头、船桨、尾叶、车轮或乘员座。莲台和瓷座沿用近轴对称形状，并调整前后层次。各方向按原生挂点与循环帧配准。

| 坐驾 | 实际原画 | 原生预览 |
| --- | --- | --- |
| 1540 蕉叶灵舟 | [原画](../../items/surroundings/icons/1540-banana-spirit-boat.png) | [四向和逐帧叠放](1540/native-contact.png) |
| 2380 七彩莲台 | [原画](../../items/surroundings/icons/2380-seven-colour-lotus-seat.png) | [四向和逐帧叠放](2380/native-contact.png) |
| 3043 碧鳞龙舟 | [原画](../../items/surroundings/icons/3043-jade-scale-dragon-boat.png) | [四向和逐帧叠放](3043/native-contact.png) |
| 3660 云绒小车 | [原画](../../items/surroundings/icons/3660-cloud-cushion-walker.png) | [四向和逐帧叠放](3660/native-contact.png) |
| 3757 逐浪竞舟 | [原画](../../items/surroundings/icons/3757-wave-racing-rowboat.png) | [四向和逐帧叠放](3757/native-contact.png) |
| 3959 清风瓷座 | [原画](../../items/surroundings/icons/3959-clear-wind-porcelain-seat.png) | [四向和逐帧叠放](3959/native-contact.png) |
| 4212 桃绒小车 | [原画](../../items/surroundings/icons/4212-peach-cushion-walker.png) | [四向和逐帧叠放](4212/native-contact.png) |
| 4563 灵萝小驾 | [原画](../../items/surroundings/icons/4563-spirit-carrot-vehicle.png) | [四向和逐帧叠放](4563/native-contact.png) |

16 条原生站走路径共 384 个非空帧位。RGB565/A32 与 BGRA8 的原生编码、帧窗、偏移、复帧和镜像保留。用林冲、关羽和赵云做了 2,304 项 Alpha 32／128 检查，面部覆盖未增加，对乘员有实质原生交叠的位置继续保留坐驾接触。隔离安装、逐帧读回、再次应用和逐字节恢复通过。实机佩戴、切换和播放节拍待走查。 [资源清单](overlay/manifest.json) · [像素、参考及挂点](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录运行复验。

```powershell
python -B assets/native-client-world/spring-native-surroundings-next-v1/prepare.py --check --fixture
```
