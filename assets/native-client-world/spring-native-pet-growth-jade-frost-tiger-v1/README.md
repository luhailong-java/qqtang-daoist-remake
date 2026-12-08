# 玉甲霜虎的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25043 的四级登记为 Model 67、七级登记为 Model 68。原创新绘取材于 [霜斑林狸的寒色毛纹与四足走姿](../spring-native-pet-growth-frost-civet-v1/84/walk/contact.png) 和 [榫甲石蝎的玉甲扣件](../spring-native-pet-growth-mortise-scorpion-v1/40/walk/contact.png)。四级是霜白软耳幼虎，七级长成更宽肩身，增加玉肩甲、颈侧冰羽和斜额玉印。

| 阶段 | 站立 | 行走 |
| --- | --- | --- |
| Model 67 | [四向读回](67/stand/contact.png) | [四向读回](67/walk/contact.png) |
| Model 68 | [四向读回](68/stand/contact.png) | [四向读回](68/walk/contact.png) |

四条 BGRA 资源合计 96 个声明帧。67 的站立和行走分别在 `236696` 和 `238396` 拼接同动作新绘 Model 68 的等偏移后段，保留各自的完整原长度。逐帧保留原生窗口、偏移、复帧与镜像，并逐字节校验两条后段。实机召唤、成长与播放待验收。 [几何与拼接证据](art-evidence.json) · [固定源契约](source-contract.json) · [独立清单](manifest.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-frost-tiger-v1/prepare.py --check
```
