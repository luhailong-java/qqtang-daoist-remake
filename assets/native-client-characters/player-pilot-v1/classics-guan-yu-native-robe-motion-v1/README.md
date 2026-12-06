# 关羽四向原生衣袍动作层

关羽站立和行走的衣袍、腿层沿用青玉、金云肩甲、象牙袖缘和红绳玉葫芦。四向行走把抬腿与错步的两只裤脚分开配准，保留原生六步相位和复用帧。 [冠脸与衣袍原生窗口合成预览](native-composite-review.png)

| 图组 | 对应原生用途 | 帧位 |
| --- | --- | ---: |
| [站立衣袍](stand/cloth/frame-00.png) 至 `stand/cloth/frame-03.png` | `object/cloth/cloth10101_stand.img`，四向短袍和云纹肩甲 | 4 |
| [站立腿层](stand/leg/frame-00.png) 至 `stand/leg/frame-03.png` | `object/leg/leg10101_stand.img`，四向收步裤脚 | 4 |
| [走路衣袍](walk/cloth/frame-00.png) 至 `walk/cloth/frame-23.png` | `object/cloth/cloth10101_walk.img`，四向各六步的袍领、带结和袖缘 | 24 |
| [走路腿层](walk/leg/frame-00.png) 至 `walk/leg/frame-23.png` | `object/leg/leg10101_walk.img`，四向各六步的裤脚和抬腿 | 24 |

[衣袍与衣裤原创母版](robe-layers-master.png)实际以[关羽人物母版](../../../characters/classics-masters-v1/guan-yu/master-rgba.png)与[四向人物原画](../../../characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png)作参考。[独立步相裤脚母版](stride-cuffs-master.png)实际以同批衣袍母版和四向人物原画作参考。两张图均经宿主管理的内置图像工具生成，实际型号及质量未披露。 [衣袍图生成回执](robe-layers-master.png.generation.json) · [步相图生成回执](stride-cuffs-master.png.generation.json)

固定档案 109 个角色配置逐一核查以上四条资源路径，默认消费者均为角色 1。原 DIMG 帧窗、偏移、非像素字节和 RGB565 重复关系已校验。逐帧读回的 A8/A32 边界偏差不超过一像素，可见面积偏差不超过 12%。稀疏步相裤脚以原生两个窗口及面积计数配准原创画稿。合成预览包含已读回的冠巾和脸谱，另有原生共享鞋、武器及装配场景待实机验收。 [源图层与角色配置](source-geometry.json) · [逐帧来源和验收](render-evidence.json)

运行 `python -B assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-robe-motion-v1/prepare.py --fixture --check` 可复验隔离安装、重复安装与恢复。指定客户端的四条路径、56 个帧位已读回。 [隔离试装回执](guan-robe-fixture-v1/fixture-receipt.json) · [实际安装回执](installation-receipt.json)
