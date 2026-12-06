# 林冲站立鞋面四向私有层

从已采用的项目原创林冲四向站姿，切取黑金鞋口和鞋尖，输出到 Role15 的 `object/leg/leg11501_stand.img`。侧视在 11×6 私有窗保留前端和脚底对位，前后视在 16×3 窗各保留两段鞋边。原生容器保持四向、100×100 演员坐标画布及四帧带符号偏移。 [原生像素预览](private-trim-preview.png) · [原创取样坐标和哈希](art-selection.json)

共享底足 `foot2` 的可见像素中，右、后、左、前仍分别有 5、62、5、62 个落在私有窗以外。共享层同时由九个默认角色引用。这四片能用于私有鞋面，完整鞋靴仍需要能覆盖这些区域的角色专用图层。这里没有修改共用素材、层序或其他角色，完整站姿和实际渲染仍待验收。 [窗口证据](../../../../docs/CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.md)

本批从已有原创帧裁切和配准。没有新的图像生成调用。原生素材通过逐帧解码及边界复验。原参考包中的像素没有进入输出。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-boots-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-boots-v1/prepare.py --check --verify-source
```
