# 四向引路云灯

玉云卷托住暖米纸灯，正面用双眼和红穗识别，背面用祥云灯纹识别，两侧各看得见一只眼睛。每个方向依次绘制悬停、抬升、亮起和回落，沿用客户端每帧 240 毫秒和 960 毫秒轨道。灯高 38 至 40 像素，保留 16 帧原有尺寸、偏移和 A8／A32 覆盖范围。用于注册的原生 `guider_*.eff` 引导轨道。

| 方向与实际资源 | 悬停 | 抬升 | 亮起 | 回落 |
| --- | --- | --- | --- | --- |
| 正面 `object/magic/magic0189.img` | [双眼平视](face/00.png) | [双翅抬升](face/01.png) | [灯芯亮峰](face/02.png) | [双穗外摆](face/03.png) |
| 背面 `object/magic/magic0190.img` | [祥云背纹](back/00.png) | [灯体上浮](back/01.png) | [祥云亮峰](back/02.png) | [后侧双穗回摆](back/03.png) |
| 左转 `object/magic/magic0191.img` | [左侧轮廓](left/00.png) | [尾部云卷上扬](left/01.png) | [左侧灯芯亮峰](left/02.png) | [左侧流苏回摆](left/03.png) |
| 右转 `object/magic/magic0192.img` | [右侧轮廓](right/00.png) | [尾部云卷上扬](right/01.png) | [右侧灯芯亮峰](right/02.png) | [右侧流苏回摆](right/03.png) |

[透明母版](master.png)收录 16 张原创姿势，[逐图生成记录](master.png.generation.json)记载实际传入的两张自有风格图、提示词、生成回执和哈希。[深浅底接触表](native-contact.png)用于核对表情、轮廓和方向，[逐帧证据](art-evidence.json)将每张派生 PNG 映射到母版位置、原生帧位与调用轨道。

`prepare.py --fixture` 在独立的原生包副本上安装、解码、复装与还原。客户端目录对照覆盖四个原始轨道和执行文件哈希。动态实机画面待验收。
