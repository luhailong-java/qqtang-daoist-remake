# 朱砂礼匣破坏画稿实际参考

一次宿主内置图像生成调用同时传入下表四张图。每张相位均从同一画条的一格裁切，逐图用途如下。工具回执未披露实际模型与画质，本次未使用 API Key。

| 编号 | 实传参考绝对路径 | 用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/gift-crate.png` | 已采用闭合箱。锁定朱漆、金云纹、盘结、铜扣、圆角与镜头 |
| B | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png` | 春灯道场底图。对照明暗与小尺寸辨识 |
| C | `E:/work/qqtang-daoist-remake/assets/maps/spring-festival-violet-rootstone-v1/rootstone-fallen.png` | 项目中已绘制的倒伏图。参考碎件着地和轮廓收低 |
| D | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` | 春节灯笼。参考手绘暖红、铜金和材质过渡 |

| 成图 | 实传图及用途 |
| --- | --- |
| [母图](master-v1.png) | A、B、C、D，与完整提示共同确定三相 |
| [开裂](cracked.png) | A 确定闭合外形、B 确定对比、C 参考破坏相位、D 确定红金材质。从左格导出 |
| [倒塌](collapsed.png) | A 确定箱体、B 确定对比、C 参考倒伏和就地碎裂、D 确定表面。从中格导出 |
| [残片](debris.png) | A 确定云纹盖板与铜角件、B 确定对比、C 参考碎件着地、D 确定朱漆断面与金边。从右格导出 |

[完整提交提示](prompt-v1.txt) · [实际提交参数](submission-v1.json) · [回执与哈希](master-v1.png.generation.json)
