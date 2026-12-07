# 传送、药水与蓄力尾光

`object/magic/magic0048.img` 包含 27 帧。每帧安排 16 条细光，通过原生尺寸读回后识别出 13–16 条独立亮斑。光条在两轮高低变化中错开明暗与上下位置，边缘为朱红，中心保留接近白色的高光。原生调色下，传送显示暖金淡光，速度药水为纵向蓝光，冲刺药水把它转成横向蓝光，蓄力显示红光。 [原生资源](magic0048.img) · [原图与四种调色预览](native-contact.png) · [27 帧路径和图像哈希](render-evidence.json)

| 实际采用的项目原创图 | 在每帧中的用途 |
| --- | --- |
| [落雷母版](../spring-native-ground-lightning-v1/descending-bolt-master.png) · [原生成回执](../spring-native-ground-lightning-v1/descending-bolt-master.png.generation.json) | 裁取第一格笔直的顶端穗光，经边缘羽化保留长条的冷亮光核。 |
| [云爆首帧](../../effects/states/cloudburst-explosion/01.png) · [原裁切记录](../../effects/states/cloudburst-explosion/01.png.provenance.json) | 裁取上方独立浅金星芒，作为中长度、尖端柔和的光条。 |
| [天降泡接地提示](../../effects/spring-sky-bubble-landing-v1/01-cue.png) · [原生成回执](../../effects/spring-sky-bubble-landing-v1/master-v1.png.generation.json) | 裁取右上游离光点，作为短小的朱色余闪。 |

`TransDoor_Enter.eff` 和 `TransDoor_Trans.eff` 各用 43 ms 帧间隔，轨道时段为 0–2890 ms。`sudu_yaoshui.eff` 两条、`chongci_yaoshui.eff` 一条均为 33 ms 帧间隔，0–600 ms 淡入淡出。`xuli1.eff` 使用 52 ms 帧间隔，0–1400 ms。五份源描述的挂点、缩放、旋转、调色和透明度键均通过核对。 [绑定与时间轴](render-evidence.json)

隔离安装、重复应用与精确恢复通过。27 帧的尺寸、带符号偏移、非像素字节以及 A8 和 A32 可见框、面积逐帧一致。实机中的传送升空、药水触发与蓄力时机待验收。 [隔离安装回执](travel-spark-fixture-v1/fixture-receipt.json)

执行 `python -B assets/native-client-effects/spring-native-travel-spark-v1/prepare.py --fixture --check` 可复验。
