# 金绶山虎的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25044 的四级登记为 Model 69、七级登记为 Model 70。原创新绘取材于 [榛栗松鼠的暖褐毛色](../spring-native-pet-growth-hazel-squirrel-v1/75/walk/contact.png) 和 [梅绶喜童的暖金暗朱绶带](../spring-native-pet-growth-plum-sash-child-v1/82/stand/contact.png)。四级以暖金肚白、眉纹和低身四足为主，七级增加宽肩虎纹、铜护胸、玉扣和红绶。

| 阶段 | 站立 | 行走 |
| --- | --- | --- |
| Model 69 | [四向读回](69/stand/contact.png) | [四向读回](69/walk/contact.png) |
| Model 70 | [四向读回](70/stand/contact.png) | [四向读回](70/walk/contact.png) |

四条 BGRA 资源合计 96 个声明帧。69 的站立和行走分别在 `177088` 和 `176896` 拼接同动作新绘 Model 70 的等偏移后段，保留各自的完整原长度。逐帧保留原生窗口、偏移、复帧与镜像，并逐字节校验两条后段。实机召唤、成长与播放待验收。 [几何与拼接证据](art-evidence.json) · [固定源契约](source-contract.json) · [独立清单](manifest.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-amber-ribbon-tiger-v1/prepare.py --check
```
