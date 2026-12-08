# 露玉水团的桶沿露珠与金光

1601 的 `NPC30036` 使用 `ImageID 33`。固定 `player33.ini` 在站立和行走登记 `cloth=13301`、`cladorn=13301`，后者的两个目标在固定散文件和包内索引都缺席。`player_z.ini` 的四向遮挡顺序均把这层置于衣层之上，深度相差 5。两条新增路径按这些原有登记装配。 [固定路线、目标与层序](source-registration.json)

现有露玉水团主层的 100×100 画布、各帧像素窗、帧序和偏移作为挂点依据。桶沿薄金反光与一颗翡翠露珠单独绘在透明层，露珠在六相行走中随水桶略微起落。4 个站立及 24 个行走帧位均保留原生 RGB565／A5 格式，角色面部保留原画，桶沿的光只占小范围。 [项目主层](../spring-native-dew-jade-slime-role33-v1/DELIVERY.md) · [原生四向叠放预览](native-contact.png)

隔离夹具通过新增、重复应用、逐字节读回、恢复缺席和异档拒绝。开始对局时的资源选择和实际动画节拍待实机验收。 [装配清单](manifest.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/creatures/spring-native-dew-jade-slime-role33-secondary-v1/prepare.py --check --fixture
```
