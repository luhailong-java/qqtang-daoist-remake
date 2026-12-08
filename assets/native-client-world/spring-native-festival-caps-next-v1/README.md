# 春节帽饰四向站走

本批为十一款商城帽饰接入地图佩戴动画。新版原生图以既有同编号原创 PNG 为画源，按服饰部件和视向配准。侧视收短远侧帽缘，部分后视转用同幅原创画稿的无饰布料、发卷或釉面。原生环向共用的花环按同一组 6 帧安装。

| 项目 | 仓库原画 | 原生帽层预览 |
| --- | --- | --- |
| 19 云绒冬帽 | [原画](../../items/hats/cloud-roaming-a/19-fleece-cloud-cap.png) | [站走与叠放](19/native-contact.png) |
| 21 玉游软帽 | [原画](../../items/hats/cloud-roaming-a/21-jade-roaming-cap.png) | [站走与叠放](21/native-contact.png) |
| 22 云羽礼冠 | [原画](../../items/hats/cloud-roaming-a/22-cloud-feather-coronet.png) | [站走与叠放](22/native-contact.png) |
| 23 竹织云笠 | [原画](../../items/hats/cloud-roaming-a/23-woven-cloud-hat.png) | [站走与叠放](23/native-contact.png) |
| 35 金桂花环 | [原画](../../items/hats/cloud-roaming-a/35-golden-blossom-wreath.png) | [站走与叠放](35/native-contact.png) |
| 36 琥珀触角帽 | [原画](../../items/hats/cloud-roaming-a/36-amber-antenna-cap.png) | [站走与叠放](36/native-contact.png) |
| 38 青翎云带 | [原画](../../items/hats/morning-courtesy-b/38-blue-plume-cloud-band.png) | [站走与叠放](38/native-contact.png) |
| 45 墨云卷发帽 | [原画](../../items/hats/cloud-masquerade-g/45-charcoal-cloud-curl-cap.png) | [站走与叠放](45/native-contact.png) |
| 46 珊瑚翠云冠 | [原画](../../items/hats/morning-courtesy-b/46-coral-jade-cloud-crown.png) | [站走与叠放](46/native-contact.png) |
| 51 桃云小章鱼帽 | [原画](../../items/hats/spirit-creatures-c/51-peach-octopus-cloud-hat.png) | [站走与叠放](51/native-contact.png) |
| 58 月兔绒帽 | [原画](../../items/hats/spirit-creatures-c/58-moon-rabbit-hood.png) | [站走与叠放](58/native-contact.png) |

22 条松散资源、428 个非空帧位。原生声明、带符号偏移、RGB565/A32、非像素字节、精确重复帧和已知左右镜像保留。用林冲、关羽、赵云核对站走帽层，Alpha 32 和 128 两档逐帧未增加面部覆盖，保留原生已有的帽体与头发连接。4 格老帧库逐一与 6 个行走衣身帧核对。原生客户端实地叠戴和动作节拍待验。 [配准记录](render-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装、读回及还原](overlay/fixture-receipt.json)

在项目根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-next-v1/prepare.py --check --fixture
```
