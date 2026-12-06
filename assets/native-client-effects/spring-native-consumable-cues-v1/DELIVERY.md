# 原生消耗品提示

拾取或使用消耗品时，客户端沿用原有出现位置、移动、透明度和时序。12 张原创药瓶在 38–46 像素高的原生帧内通过底色和正面纹章区分用途。表中链接指向安装图像逐帧解码得到的 PNG。

| 原生编号 | 画面与用途 | 消费轨道 |
| --- | --- | --- |
| 61 | [蓝瓶单火纹](flame.png)，火焰药水 | `huoyan_yaoshui.eff` |
| 62 | [琥珀瓶双火纹](super-flame.png)，超级火焰 | `chaoji_huoyan.eff` |
| 63 | [朱红瓶轻羽纹](speed.png)，速度药水 | `sudu_yaoshui.eff` |
| 64 | [水青瓶单滴纹](syrup.png)，普通糖浆 | `putong_tangjiang.eff` |
| 65 | [碧绿瓶双滴纹](super-syrup.png)，超级糖浆 | `chaoji_tangjiang.eff` |
| 66 | [浅青长瓶泡环纹](concealment.png)，透明泡泡 | `toumingpaopao_yaoshui.eff` 两条轨道 |
| 67 | [宝蓝瓶金星与红结](universal.png)，万能药水 | `wanneng_yaoshui.eff` |
| 71 | [紫灰瓶疾风纹](dash.png)，冲刺药水 | `chongci_yaoshui.eff` 两条轨道 |
| 107 | [冰蓝瓶雪花盾](ice-resistance.png)，寒冰抵抗 | `hanbindikang.eff` |
| 108 | [正红瓶火焰盾](fire-resistance.png)，火焰抵抗 | `huoyandikang.eff` |
| 109 | [紫瓶雷光盾](lightning-resistance.png)，闪电抵抗 | `shandiandikang.eff` |
| 111 | [碧玉瓶新芽盾](antidote.png)，解毒药 | `jieduyao.eff` |

[透明母版](master.png)由内置图像工具绘制。实际参考图、提示词、实际参数和散列见[生成记录](master.png.generation.json)。[浅深底原尺寸与 2× 对照](native-contact.png)用于检查瓶型、纹章和状态区分。[逐图证据](art-evidence.json)记录母版裁切位置、已使用的原生包路径、12 个轨道文件中的 14 条绑定、各轨关键时间及编码前后的透明轮廓。

在仓库根目录运行 `python assets/native-client-effects/spring-native-consumable-cues-v1/prepare.py --check --fixture` 可从固定源包复验。安装包将替换范围限制在 12 条图像路径。两份隔离回执记录了字节读回、重复安装和准确恢复。 [原始基底隔离回执](consumable-cues-fixture-v1/fixture-receipt.json) · [最近实机基底的隔离回执](consumable-cues-live-v1/fixture-receipt.json)
