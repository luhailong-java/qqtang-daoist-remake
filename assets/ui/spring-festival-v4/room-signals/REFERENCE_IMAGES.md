# 春节大厅与房间状态图的实际参考

三枚 256×256 RGBA 图标从同一张真实透明母图分离，图上留空文字。三种状态以不同的主体轮廓和色块区分。40 与 56 像素在浅绢和深玉底上完成静态目视检查。

[原样提示词](prompt-v1.txt) · [实际提交](submission-v1.json) · [返回记录](result-v1.json) · [文件和切片校验](manifest.json)

## 透明母图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/master-v1.png`。以下两张参考均先打开，再按顺序作为内置 imagegen 的真实图像输入。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/preview-32-48.png` 用于本项目已制作状态图的圆润手绘质地、暖金收边与小尺寸轮廓清晰度。
- `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 用于温润玉石、朱砂节庆点缀和暖铜边，源图在 `F:/work/image/designs/team-ui-v2/team-ui-v2.png`。

第一张参考拼图由以下四张运行图组成，采用 32、48 像素与深浅两底，未把单项截图额外作为图像输入。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/seat-waiting.png` 为浅绢空席坐垫。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/seat-closed.png` 为关闭席位的玉铜锁。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/companion-ai.png` 为 AI 席的小机关灵。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/rooms-empty.png` 为空列表纸架。

## 逐图切片

三张切片直接取自 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/master-v1.png`，逐图继承两项实际生成参考。切片按透明沟槽分离，Alpha 1–3 的底外噪点清零，再等比缩放并补透明内边距。

| 成图绝对路径 | 实际参考绝对路径及用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/ready.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/preview-32-48.png` 用于紧凑重心与暖金收边。 `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 用于碧玉和朱砂绳结的节气色。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/playing.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/preview-32-48.png` 用于粗实剪影与小尺寸辨识。 `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 用于朱砂、浅绢和暖铜过渡。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/full.png` | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/preview-32-48.png` 用于门锁类状态的暖金材质和简单剪影。 `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/team-ui.png` 用于深玉底签和细铜金层。 |

## 深浅底预览

预览拼图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/room-signals/room-signals-40-56.png` 由上表的 `ready.png`、`playing.png`、`full.png` 三张成图按同一顺序组合。40 像素下葫芦双珠、鼓面和锁梁均可区分。实际界面布局和用户视觉验收仍待确认。 [查看预览](room-signals-40-56.png)

使用 `python -B assets/ui/spring-festival-v4/room-signals/prepare.py --check` 逐字节复查 PNG、预览和清单。
