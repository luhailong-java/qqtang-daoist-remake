# 铁扇公主原生胜负、等待与机关触发

Role22 默认衣层 `12201` 已制作五条普通动作，共 46 个非空帧位和 1 个原生空位。保留双髻、金玉冠、翡翠耳坠、朱绦、云绣罗袍和紧贴体侧的芭蕉扇。 [角色登记及动作资源键](routing-evidence.json)

| 资源及逐帧预览 | 原画用途和实际输入 |
| --- | --- |
| [胜利 3 帧](win-native-contact.png) | [三格原画](win-master.png)用于执扇微笑、颔首和举袖欢庆。实际传入[铁扇公主母图](../../../characters/classics-masters-v1/tie-shan-gong-zhu/master-rgba.png)与[唐僧胜利图](../classics-tang-seng-native-results-v1/win-master.png)。 [生成回执](win-master.png.generation.json) |
| [退场 9 帧](die-native-contact.png) | [玉云三格原画](die-master.png)用于首位高处淡影及后续玉环和云尾上升。保存了原生 Alpha 变化与末空帧。实际传入铁扇公主母图与[扈三娘玉云退场图](../classics-hu-sanniang-native-results-v1/die-master.png)。 [生成回执](die-master.png.generation.json) |
| [落败 2 帧](lose-native-contact.png) | [双相哭泣原画](lose-master.png)用于掩袖短泪和坐身长泪。实际传入铁扇公主母图与[扈三娘双相落败图](../classics-hu-sanniang-native-results-v1/lose-master.png)。 [生成回执](lose-master.png.generation.json) |
| [等待 9 帧](wait-native-contact.png) | [六格原画](wait-master.png)用于呼吸、眨眼、拂袖和回稳，保留后三帧复用。实际传入铁扇公主母图与[关羽等待图](../classics-guan-yu-native-wait-trigger-v1/wait-master.png)。 [生成回执](wait-master.png.generation.json) |
| [机关触发 23 帧](trigger-native-contact.png) | [十一格原画](trigger-master.png)用于警觉、先后侧倾、向上缩身和落地蹲伏，保留源帧复用及侧移。实际传入铁扇公主母图与[关羽机关触发图](../classics-guan-yu-native-wait-trigger-v1/trigger-master.png)。 [生成回执](trigger-master.png.generation.json) |

两套隔离夹具都核对了安装、重复应用后无新增写入、逐资源解包读回及数据包与索引逐字节还原。装配快照基线的 6,087 条资源由读回回执和包哈希确认。实际模型和画质未由宿主披露，实机节拍和画面待目验。 [固定原包夹具](stock-overlay/fixture-receipt.json) · [既有装配快照夹具](patched-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-iron-fan-native-actions-v1/prepare.py --check --fixture
```
