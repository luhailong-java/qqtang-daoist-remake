# 玉笋跃兔的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25046 的四级登记为 Model 73，七级登记为 Model 74。原创造型参考项目 [雪地山兔四向原画](../../creatures/spring-native-adventure-pair-role141-v1/30101-half1.png) 的耳根和后足，以及 [竹纸灵原画](../../creatures/spring-native-paper-bamboo-role127-v1/30080-idle.png) 的竹青叶片。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 73 | 粉耳、短尾和青竹芽。低身蓄步时耳朵贴背，起跳时伸出前掌并收后足。 | [停歇](73/stand/contact.png) · [跃步](73/walk/contact.png) |
| 七级 Model 74 | 较长的双耳、分开的后足和加宽的玉笋领饰。原生跃步允许更明显的身体离地。 | [停歇](74/stand/contact.png) · [跃步](74/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。源离地位置及接地变化逐帧配准，地影使用单独窗口。画布、帧边界、挂点、原生镜像及复帧均保留。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长及播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-shoot-hare-v1/prepare.py --check
```
