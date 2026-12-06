# 关羽四向原生头部动作层

关羽站立与行走时的青巾、金边玉扣、卧蚕眉、暖红脸和黑髯均分层绘制，按原生动作的右、后、左、前方向和偏移套合。四向行走保留六步相位和既有复用帧，在后摆和须梢加入轻微位移。 [原生窗口合成预览](native-review.png)

| 图组 | 实际用途 | 原生帧位 |
| --- | --- | ---: |
| [站立冠巾](stand/hair/frame-00.png) 至 `stand/hair/frame-03.png` | `object/hair/hair10101_stand.img`，四个方向的头巾、金边、发鬓和后束巾 | 4 |
| [站立脸谱](stand/face/frame-00.png) 至 `stand/face/frame-03.png` | `object/face/face10101_stand.img`，四个方向的底脸、眉眼与黑髯 | 4 |
| [走路冠巾](walk/hair/frame-00.png) 至 `walk/hair/frame-23.png` | `object/hair/hair10101_walk.img`，各方向原生六步位置中的青巾 | 24 |
| [走路脸谱](walk/face/frame-00.png) 至 `walk/face/frame-23.png` | `object/face/face10101_walk.img`，各方向六步位置中的脸谱 | 24 |

[八格原创分层母版](head-layers-master.png)的上行是四向冠巾，下行是四向脸谱，实际参考[关羽人物母版](../../../characters/classics-masters-v1/guan-yu/master-rgba.png)与[四向人物原画](../../../characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png)。创作使用宿主管理的内置生图，实际型号与质量字段未披露。 [逐图生成凭据](head-layers-master.png.generation.json) · [提示词](head-layers-prompt.txt)

固定档案的 109 个角色配置逐一核查，四条路径仅由角色 1 的站立与行走配置选中。原生帧位置、窗口、图层顺序、原槽复用和 DIMG 非像素内容均通过检查。读回后的 A8 与 A32 边界各边偏差在一像素以内，可见面积各自偏差在 12% 以内。 [角色绑定和源结构](source-geometry.json) · [逐帧来源及验收](render-evidence.json)

在仓库根目录执行 `python -B assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-head-motion-v1/prepare.py --fixture --check` 可复验隔离安装、重复安装与原版本恢复。冠巾与脸谱已经装入指定客户端，并读回全部 56 个帧位。装备组合、配色伴随层及实机画面仍待验收。 [隔离验收回执](guan-head-fixture-v1/fixture-receipt.json) · [实际安装读回](installation-receipt.json)
