# 玉铃奶牛的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25022 的四级登记为 Model 41、七级为 Model 42。两级原创设计取材于项目[玉牛概念卡](../../items/petcards/icons/28033-fortune-jade-calf-card.png)里的奶白皮毛、炭色花斑、金色牛角和玉牌。概念卡提供造型参考，模型级别取自固定宠物配置。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 41 | 短金角、小玉铃和不对称花斑。四蹄交替，耳缘和尾尖随步幅起落。 | [站立](41/stand/contact.png) · [行走](41/walk/contact.png) |
| 七级 Model 42 | 长金角、青衣与玉牌。双足踏步，手袖与后摆随步移动，背面可见摆动的尾巴。 | [站立](42/stand/contact.png) · [行走](42/walk/contact.png) |

四条松散资源共 96 个帧位，保持原生画布、透明像素模式、每帧尺寸、偏移和复帧。隔离安装、重复应用和恢复均通过。成长触发、召唤与实际播放待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-calf-v1/prepare.py --check
```
