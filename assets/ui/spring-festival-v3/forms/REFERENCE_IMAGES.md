# 春节表单底板和关闭图标

两张母图分别由内置 `image_gen.imagegen` 绘制。保存的提交记载了实际附入的图像路径，生成记录附有原图 SHA-256 和工具返回。图中的输入内容全部留空，关闭图案只有功能用的象牙色交叉线。 [输入框提示词](field-prompt-v1.txt) · [输入框生成记录](field-master-v1.png.generation.json) · [关闭图标提示词](close-prompt-v1.txt) · [关闭图标生成记录](close-master-v1.png.generation.json)

## 输入框九切底图

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/input-base.png`，母图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/field-master-v1.png`。

| 实际图像输入 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-frame.png` | 参考原项目纸绢与薄金边的层次，并将细玉线用在输入框内侧。 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/tooltip-paper.png` | 参考暖纸留白和细纹。实际附入项目快照，来源 `F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png`。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` | 参考朱砂与暖金的春节配色，转换为两侧小梅瓣。 |

## 朱砂关闭印

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/close.png`，母图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/close-master-v1.png`。

| 实际图像输入 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/parchment-frame.png` | 参考手绘暖金包边与圆润边角。 |
| `E:/work/qqtang-daoist-remake/assets/ui/jade-parchment-v1/references/tooltip-paper.png` | 参考象牙纸色。实际附入项目快照，来源 `F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png`。 |
| `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` | 参考朱砂和古金，与现有春节控件统一。 |

## 切片与可读性

- `input-base.png` 为 680×64 RGBA。CSS 九切为 `20 43 fill / 11px 24px stretch`，文字横向留白至少 26px。150×36、328×46 静态缩放的墨绿 `#284938` 最低实测 7.98:1，禁用墨灰 `#6a644f` 最低实测 4.73:1。对比采样基于源图填充区域与上述文字色。实际焦点、错误和禁用交互由界面样式负责。
- `close.png` 为 132×132 RGBA。在两种底色下展示 18、24、32 像素预览。使用 24–32 像素图标时需由外层按钮保留原有点击区域及可访问名称。
- 预览拼图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v3/forms/preview-forms.png` 仅使用本页两张成图。母图保留原始 PNG，派生版只清理 Alpha 低于 4 的像素并裁边、缩放。 [尺寸与哈希](manifest.json) · [深浅底切片预览](preview-forms.png)

使用 `python -B assets/ui/spring-festival-v3/forms/prepare.py --verify` 进行字节对比与可读性复算。
