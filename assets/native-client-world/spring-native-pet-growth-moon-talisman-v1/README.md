# 月穗巫偶的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25040 的四级登记为 Model 61、七级登记为 Model 62。银发、靛蓝围巾和月形发饰以项目 [月影概念卡](../../items/petcards/icons/28022-own-moon-shadow-card.png) 为参考。兔灵的耳根、脚掌和四方向取材于 [朱绳玉铃兔原生走姿](../spring-native-pet100-silk-rabbit-v1/walk/contact.png)。

| 阶段 | 四方向造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 61 | 月钗、青绢短披和手绳。主形悬停或漂移，裙脚与飘带随相位变化。 | [悬停](61/stand/contact.png) · [漂移](61/walk/contact.png) |
| 七级 Model 62 | 较大的月冠、金边袍和伴随的兔灵。主形、兔灵和地影在各自的源窗口投影。 | [悬停](62/stand/contact.png) · [漂移](62/walk/contact.png) |

Model 62 的兔灵来自同一注册帧内的已有构成。独立透明岛按原边缘定位，重叠帧按低位粉白毛色区域估计位置，并在证据中标注。四条松散 BGRA 资源共 96 帧，保留画布、帧边界、挂点、复帧和原生镜像。隔离安装、重复应用及逐字节恢复通过。实际召唤、成长和播放节拍待实机验收。 [绘制与逐帧依据](overlay/art-evidence.json) · [固定源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-moon-talisman-v1/prepare.py --check
```
