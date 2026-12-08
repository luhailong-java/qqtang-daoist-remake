# 玉夜蝠的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25034 的四级登记为 Model 57，七级登记为 Model 58。原创造型取材于项目[玉夜蝠概念卡](../../items/petcards/icons/28046-jade-night-bat-card.png)的灰绒、紫翼膜、暖色眼睛与玉坠。模型编号和阶段来自固定宠物配置。

| 阶段 | 四方向造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 57 | 短耳和小玉扣。张翼、收翼与挥翼复位沿用原生高度。 | [悬停](57/stand/contact.png) · [飞行](57/walk/contact.png) |
| 七级 Model 58 | 较长立耳、翼骨纹和玉扣金边。左右翼按朝向独立绘制，展开时关节、翼尖和耳尖有不同摆幅。 | [悬停](58/stand/contact.png) · [飞行](58/walk/contact.png) |

四条松散 BGRA 资源共 96 个帧位。身体与地影用各自原生画窗定位，保留源离地空隙和地面锚点，逐帧校验偏移、复帧和镜像。隔离安装、重复应用和逐字节恢复通过。实机召唤、成长和播放节拍待验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-night-bat-v1/prepare.py --check
```
