# 唐僧原生四向站立与行走

固定客户端的 `player6.ini` 将唐僧的站走登记到 `10601` 的发冠、面部、袈裟、鞋靴与僧卷。每层有四个站姿与四方向各六个行走帧，共 10 条专属原生路径、140 个非空帧位。按原生顺序为右、背、左、前。保留各帧偏移、画窗、像素格式、原生层级和原有重复帧。 [角色登记及逐条原生证据](routing-evidence.json)

本批按项目唐僧母稿的袈裟、玉冠、左手朱册和金边布靴绘制。造型使用母稿中的实际采样色。两侧的冠檐、面部形状、袈裟交叠和朱册可见面独立绘制，背向保留冠后与僧卷。六相步态由脚步间距、承重与抬足调整。背向 `npack` 与前向遵循原有共用的僧卷帧。宿主图片生成触发使用额度限制后，本批采用 `paint.py` 的程序绘制与抗锯齿栅格化。 [唐僧母稿](../../../characters/classics-masters-v1/tang-seng/master-rgba.png) · [逐方向原生绘制](paint.py) · [四方向站姿和六相步态](native-contact.png)

固定包和指定客户端数据快照均通过隔离安装、原生读回、重复安装与精确还原。玩家注册、叠放配置、固定程序哈希及松散资源覆盖以指定客户端只读核验。原生头、身、脚共用层沿用其现有路径，共用像素预览存放于本地 `.artifacts`。实际上场时的步态、换装叠层与染色仍待实机验收。 [固定包清单](tang-seng-locomotion-stock-v1/manifest.json) · [固定包回执](tang-seng-locomotion-stock-v1/fixture-receipt.json) · [客户端快照清单](tang-seng-locomotion-snapshot-v1/manifest.json) · [客户端快照回执](tang-seng-locomotion-snapshot-v1/fixture-receipt.json)

在仓库根目录复验固定源包。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-tang-seng-native-locomotion-v1/prepare.py --check --fixture
```
