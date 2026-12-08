# 丹羽企鹅的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25031 的四级登记为 Model 51、七级为 Model 52。两级原创设计从[云鸭走姿](../../characters/spring-native-cloud-duck-walk-v1/walk-master.png)取材足拍和羽形，从[金冠灵鹤原画](../../native-client-ui/extra-icons-v1/painted-cells/class-019.png)取材暖色冠羽和领饰。模型级别由固定宠物配置给出。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 51 | 丹色短羽、浅腹和蓝绿羽衣。双脚轮流抬落，短翅轻摆。 | [站立](51/stand/contact.png) · [行走](51/walk/contact.png) |
| 七级 Model 52 | 展开的丹羽冠、金扣和长领绢。踏步时侧翅、冠羽和绢带各自摆动。 | [站立](52/stand/contact.png) · [行走](52/walk/contact.png) |

两级各保留四个静态站位和 24 个行走帧，共 56 个原生 BGRA 帧位。逐帧保留尺寸、偏移、复帧和原生镜像，隔离安装、重复应用和逐字节恢复通过。实际召唤、成长和播放节拍待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-plume-penguin-v1/prepare.py --check
```
