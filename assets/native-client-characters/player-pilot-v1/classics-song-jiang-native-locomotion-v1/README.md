# 宋江四向站立和行走

宋江的原生 Role9 使用 `10901` 的发、脸、衣、鞋四层。原始 INI 与活跃 `player9.cfg` 的站走指向一致，共 8 条专属资源、112 个非空帧。发层绘入乌巾及金云扣，衣层绘入墨玉袍和手持卷文，脸部保留短髭与山羊胡。造型取自项目宋江母图及已装等待和胜利画稿。 [图源与原生挂接](routing-evidence.json)

每个帧位保留原生窗口、位置、颜色格式、重复组和左右镜像关系。合成图和 APNG 均由写回后解码的四层原创图按原生层序叠放。APNG 每帧 90 毫秒用于查视向和步态。 [原生合成图](review/native-contact.png) · [向右](review/right.apng) · [向后](review/up.apng) · [向左](review/left.apng) · [向前](review/down.apng)

固定包和装配包通过确定性重建、隔离试装、逐帧读回、重复安装和恢复。共有头、身、脚的叠层露出已逐帧量化，真实对局、装备遮挡和节拍待验收。 [固定包隔离回执](song-jiang-role9-stock-v1/fixture-receipt.json) · [装配包隔离回执](song-jiang-role9-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-song-jiang-native-locomotion-v1/prepare.py --fixture --check
```
