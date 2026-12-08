# 福车与云座原生美术

五套饰物在商品原画上重构正、侧、后视，装配原生站立和行走，共十条路径、240 个非空帧位。各视角使用相同编号的项目原创画面。保留原生的帧原点、方向、复帧和镜像关系，同时按固定客户端的遮挡层检查三位角色的乘坐位置与面部露出。

| 商品 | 实际使用的原创画面 | 用途与叠放预览 |
| --- | --- | --- |
| 1542 福猪车 | [福猪车原画](../../items/surroundings/icons/1542-auspicious-pig-cart.png) | 车轮、耳片、盖板和下沿合成侧面及无面孔车背。[四向站走](1542/native-contact.png) |
| 2377 云龟座 | [云龟座原画](../../items/surroundings/icons/2377-cloud-tortoise-seat.png) | 云卷绕出侧面和背部，玉坠保留在原来下侧。[四向站走](2377/native-contact.png) |
| 3653 福包碗 | [福包碗原画](../../items/surroundings/icons/3653-fortune-bun-bowl.png) | 玉座、包子和朱釉碗缘在转向中保持相连。[四向站走](3653/native-contact.png) |
| 3905 星葫飞舱 | [星葫飞舱原画](../../items/surroundings/icons/3905-star-gourd-flight-pod.png) | 座舱、环形底舱和蓝焰喷口按原生显示窗口转向。[四向站走](3905/native-contact.png) |
| 4426 缘起玫瑰 | [缘起玫瑰原画](../../items/surroundings/icons/4426-affinity-rose-garland.png) | 朱红花冠与绿叶在背视围绕身体下半部。[四向站走](4426/native-contact.png) |

[装配清单](spring-native-surroundings-cart-cloud-v1-loose-transaction/manifest.json) · [逐帧遮挡与实际原画校验](render-evidence.json) · [隔离安装与还原记录](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

南瓜车、纪念桨艇、星际飞艇和四组环绕饰物各有需调整的帧，当前随验证记录保留原始路径。五件已装配饰物的换装和对局播放待实机验收。

```powershell
python -B assets/native-client-world/spring-native-surroundings-cart-cloud-v1/prepare.py --check --fixture
```
