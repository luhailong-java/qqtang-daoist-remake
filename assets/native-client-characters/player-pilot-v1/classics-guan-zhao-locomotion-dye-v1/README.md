# 关羽和赵云的原生站走染色层

关羽的头巾和腿饰、赵云的衣身、头发、冠盔和腿饰均有四向站立及行走染色层。两人共 12 条路径、168 个有效帧位，取色来自指定客户端已启用的原创主图。关羽保留头巾与腿饰的金边。赵云衣身选择赤绦和青色布片，保留亮色饰边，冠盔保留暖金饰纹。

固定原生渲染器先画普通图，再用相同帧号、方向和坐标叠画着色层。逐帧 PNG 从装配用 IMG 回读，A32 可见区域均落在配对主图的可染材质内。原帧窗、像素布局、重复位和四向次序均通过核对。预览每组依次展示主图、灰度染色层以及青蓝合成示例，客户端实机颜色仍待验收。 [四向叠放预览](native-contact.png) · [角色登记与渲染依据](routing-evidence.json)

固定包和指定客户端包副本均通过隔离装配、重装、读回和逐字节恢复。 [固定包回执](guan-zhao-locomotion-dye-stock-v1/fixture-receipt.json) · [装配包回执](guan-zhao-locomotion-dye-active-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-guan-zhao-locomotion-dye-v1/prepare.py --check --fixture
```
