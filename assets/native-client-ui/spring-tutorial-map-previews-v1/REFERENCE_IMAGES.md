# 春节教程地图缩略图实际参考

三张项目内原图同一次提交给宿主内置图像工具。调用未使用 API Key，工具回执未提供实际模型或质量。固定 QQTang-Local 缩略图用于识别课件类别以及核对路径和容器，生成母图只收到下表三张项目原图。

| 编号 | 当次实传参考绝对路径 | 角色 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/references/image/current-20261127/01-mail-event.png` | 用户指定邮件风格，参考暖纸绢、哑金和协调的浅色对比 |
| B | `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` | 用户指定组队风格，参考深浅玉色、描边及朱砂点缀 |
| C | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png` | 本项目原创春灯道场，参考俯视镜头、浅玉石地、象牙护栏及梅花 |

| 成图 | 实传参考用途 |
| --- | --- |
| [四格母图](master-v1.png) | A、B、C 共同约束材质、色调及俯视镜头。生成一张 1374 × 1145 RGB 母图 |
| [开阔场](decoded/tutorial01_1.png) | 母图左上，A 和 B 固定暖纸与玉色关系，C 提供开放浅玉庭院与梅花笔触 |
| [拐角台](decoded/tutorial02_2.png) | 母图右上，A、B 固定象牙和玉石对比，C 约束俯视石阶与道场石地 |
| [环形场](decoded/tutorial03_1.png) | 母图左下，A 参考暖金材质，B 参考玉青层级，C 参考暖金石条和浅玉地面 |
| [通道场](decoded/tutorial04_1.png) | 母图右下，A、B 参考连续米白线条与朱砂颜色，C 固定三道俯视分区的石地材质 |

DIMG 及对应解码 PNG 均取上述母图各象限。目标路径、源 SHA-256 和帧规格来自同 SHA 的固定 QQTang-Local 包及项目覆盖账。 [完整实际发送提示](prompt-v1.txt) · [提交](submission-v1.json) · [工具回执](result-v1.json) · [生成记录与哈希](master-v1.png.generation.json)
