# 女儿国国王原生四向站立与行走

Role19 的 `player19.ini` 将发型、脸部、粉金袍、青玉靴和凤冠的站走绑定到五条 `11901` 专属图层。每层有四向站立和四方向各六个行走位置，共十条 DIMG、140 个非空帧位。保留原生右、背、左、前的顺序，以及帧窗、偏移、颜色格式和复帧关系。 [角色与动作帧证据](routing-evidence.json)

沿用项目母稿的实际颜色，分别绘制各朝向的发髻、朱花钿、粉金绢袖及青玉如意。青玉靴随服饰绘制，六相步态分别安排支撑脚与抬足。此次使用 `paint.py` 原创绘制和抗锯齿栅格化。 [项目母稿](../../../characters/classics-masters-v1/nu-er-guo-wang/master-rgba.png) · [绘制源](paint.py) · [四向站走原生图](native-contact.png)

已对原共享足层和原创暗布足层分别合成 28 个姿势，全部透明度逐字节一致。13 个位置发生可见颜色变化，均位于原生足层窗内。固定包与指定客户端快照都通过隔离安装、原生读回、重复安装和逐字节恢复。正式动作节拍、染色和换装叠层待实机验收。 [固定包夹具](queen-locomotion-stock-v1/fixture-receipt.json) · [客户端快照夹具](queen-locomotion-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-queen-native-locomotion-v1/prepare.py --check --fixture
```
