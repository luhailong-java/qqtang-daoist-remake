# 镇林木魁与砂鼎铜兽的原生站走

镇林木魁与砂鼎铜兽各有六帧待机和四向 24 帧行走。沿用源衣层 `cloth18706` 的画窗、偏移、像素格式和步相，使用各自的外观号和衣层。五张战场共六处首领放置采用新图，1631 的两种首领同时使用各自外观。坐标、行为和首领标记保留。 [绑定和逐帧证据](render-evidence.json) · [原生清单](appearance-manifest.json)

已装配副本通过新增索引的试装、完整读回、重装及回滚。原生客户端显示与动画节拍待目验。 [隔离回执](appearance-fixture-receipt.json)

| 原画 | 用途与生成回执 |
| --- | --- |
| [镇林木魁待机](30088-idle.png) | 正面树根站姿、呼吸和眨眼，保留低垂玉木槌。 [实际参考和回执](30088-idle.png.generation.json) · [原生帧](200/stand-contact.png) |
| [镇林木魁行走](30088-walk.png) | 三个手绘朝向，各含六拍落地、沉身与换脚。左右侧按固定源画的镜像关系装配。 [实际参考和回执](30088-walk.png.generation.json) · [原生帧](200/walk-contact.png) |
| [砂鼎铜兽待机](30089-idle.png) | 正面铜鼎站姿、呼吸、眨眼和木铃小幅摆动。 [实际参考和回执](30089-idle.png.generation.json) · [原生帧](201/stand-contact.png) |
| [砂鼎铜兽行走](30089-walk.png) | 三个手绘朝向交替落脚，保留鼎耳、铜箍和下垂小铃。左右侧按固定源画的镜像关系装配。 [实际参考和回执](30089-walk.png.generation.json) · [原生帧](201/walk-contact.png) |

```powershell
python -B assets/creatures/spring-native-adventure-pair-role131-v1/prepare.py --check
```
