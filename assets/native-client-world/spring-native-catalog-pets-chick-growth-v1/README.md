# 彩羽灵鸡的四级幼态

固定原生 `config/PetCfg.ini` 将宠物类型 25013 的四级登记为 Model 25，七级登记为 Model 26。四级幼雏有绒羽、短金喙和簇状红冠，采用更低的身体与单独弯曲的腿趾。走路时前后轮流提足，并带动翅梢和冠羽。原生站和走各 24 个帧位。

| 项目原画 | 实际用途 |
| --- | --- |
| [26 号彩羽灵鸡原画](../../native-client-ui/extra-icons-v1/painted-cells/class-022.png) | 固定成长身份、红冠绒羽细节和金喙色系 |
| [青羽云鸭四向步态](../../characters/spring-native-cloud-duck-walk-v1/walk-master.png) | 参考独立正侧背构图，以及抬足和转向时的落点 |

[站姿回读](stand/contact.png) · [行走回读](walk/contact.png) · [成长登记与逐帧证据](overlay/art-evidence.json) · [源契约](overlay/source-contract.json) · [清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

保留四向索引、声明画布、帧位、RGB565/A32、帧偏移和原生复帧。独立安装、重复应用、逐帧回读、还原通过。实际召唤、成长切换和对局播放待验收。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-chick-growth-v1/prepare.py --check
```
