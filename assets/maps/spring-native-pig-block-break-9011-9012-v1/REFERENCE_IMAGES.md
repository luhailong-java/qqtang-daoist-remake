# 猪场爆毁动作实际参考

五张项目原图在同一宿主内置生成调用中作为真实输入。母图含八个独立画稿，实际生成尺寸 1774 × 887，透明 RGBA。调用无型号及质量选择器，返回没有披露本次实际型号及质量。 [完整提示](prompt-v1.txt) · [实传参数](submission-v1.json) · [工具回执](result-v1.json) · [逐图来源记录](break-master-v1.png.generation.json)

| 实际参考路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/maps/pig/pieces/9011-rice-block-v2.png` | 上排四帧，米团纹样、朱漆金边底座和玉花扣 |
| `E:/work/qqtang-daoist-remake/assets/maps/pig/pieces/9012-wooden-crate-v3.png` | 下排四帧，竖木纹、金属箍、青玉云纹和玉钉 |
| `E:/work/qqtang-daoist-remake/assets/maps/spring-native-tutorial-bun-completion-v1/break/native-break-review-2x.png` | 两组破坏共用的四相构图、碎片密度和轮廓层次 |
| `E:/work/qqtang-daoist-remake/references/image/current-20261127/01-mail-event.png` | 米白质感、哑光暖金、圆润装饰 |
| `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` | 青玉细节与手绘体积 |

| 文件 | 用途 |
| --- | --- |
| [爆毁母图](break-master-v1.png) | 八张实际生成动作组成的透明图版 |
| [米团砖开裂](9011/die-00.png) · [裂缝错位](9011/die-01.png) · [抬起](9011/die-02.png) · [底座碎裂](9011/die-03.png) | 从母图上排顺序取四相，配准到原生爆毁资源 |
| [木箱开裂](9012/die-00.png) · [木板错位](9012/die-01.png) · [抬起](9012/die-02.png) · [木条碎裂](9012/die-03.png) | 从母图下排顺序取四相，配准到原生爆毁资源 |
| [米团砖站立](9011/stand-00.png) · [木箱站立](9012/stand-00.png) | 以实传列表前两张原有同编号稿为源，调整构图和木箱角部透明边后导出 |
| [原生序列对照](native-contact.png) | 根据源偏移装配的原生解码像素 2 倍预览 |

源图裁区、尺寸换算、木箱圆角和最终碎裂帧透明边阈值均随输出保存。 [原生帧派生记录](manifest.json)
