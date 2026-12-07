# 商城精选糖泡后六款

六组原画用于糖泡落地至引爆前的驻留循环。四格图集中，独立姿势按原生顺序取用，重复位沿用同一张画。每个目录内的 `master.png.generation.json` 列出实际传入的同编号项目库存画稿与已装配原生糖泡参考。

| 对局糖泡 | 生成母图 | 原生动作 |
| --- | --- | --- |
| 414 桃玉灵蛋 | [原画](414/master.png) | [bomb20](414/bomb20_stand.img) |
| 1005 赤焰灵珠 | [原画](1005/master.png) | [bomb21](1005/bomb21_stand.img) |
| 1026 心语玉露 | [原画](1026/master.png) | [bomb22](1026/bomb22_stand.img) |
| 1027 瑞雪玉泡 | [原画](1027/master.png) | [bomb23](1027/bomb23_stand.img) |
| 1073 巧果礼泡 | [原画](1073/master.png) | [bomb24](1073/bomb24_stand.img) |
| 1080 夜游云骨泡 | [原画](1080/master.png) | [bomb25](1080/bomb25_stand.img) |

固定商城配置中的六款均已核对到原生资源。6 条路径共 24 个帧位，保留原画窗、坐标、像素模式和三个原生复帧。隔离试装通过读回、重复应用及逐字节恢复。原生对局中的出场节拍、格心和与爆炸的衔接待实机核验。 [原生尺寸与放大预览](native-contact.png) · [实际原画和商城路由](render-evidence.json) · [试装与恢复](fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-featured-bubbles-second-v1/prepare.py --check --fixture
```
