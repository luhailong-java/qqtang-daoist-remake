# 罐妖毒雾与冲击烟云

44 号绘制从团状爆开到散去的十帧烟芯。45 号绘制从横向突起到断续散去的十三帧外围烟云。两组透底原画使用浅米色与玉灰，原生轨可以继续分别施加罐妖毒雾的青绿、震地的暖色和冰阵的青光。

内置 ImageGen 实际上传 [毒息提示原画](../spring-native-combat-warnings-v1/poison.png) 作为危险色参考，并上传 [罐妖受击原画](../../creatures/spring-terracotta-jar-states-v1/hurt.png) 作为地图角色的笔触与明暗参考。[透底母图](master.png) · [生成回执](generation.json) · [提示词](prompt.txt)

| 原生轨 | 静态时窗 |
| --- | --- |
| 1603 罐妖陷阱与其他毒雾引用 | [毒雾](time-windows/duqibaozha/contact.png) · [毒雾变体](time-windows/duqibaozha_1/contact.png) |
| 变身及震地烟 | [变身](time-windows/bianshen_zhu/contact.png) · [震地](time-windows/dadichandou2/contact.png) |
| 冰阵烟云 | [蓄力](time-windows/zuhebin/contact.png) · [落冰](time-windows/zuhebinluo/contact.png) |

6 份原生 EFF 的 12 条引用轨保留键时、平移、角度、缩放、色调和资源索引。23 个帧位均可从产物重新解码。隔离装配、重复应用以及包与索引字节恢复通过。实机播放待验收。[逐帧和时间参数](art-evidence.json) · [安装清单](jar-and-burst-mist-packed-transaction-v1/manifest.json) · [隔离回执](jar-and-burst-mist-packed-transaction-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-effects/spring-native-jar-and-burst-mist-v1/prepare.py --check --fixture
```
