# 房主交接画稿的实际参考

宿主内置图像工具一次生成三格画条。实际模型与质量没有返回字段，生成回执标记为未确认。项目配置目标与工具提交参数分别保留，未使用 API Key。

| 编号 | 实传参考绝对路径 | 本次用途 |
| --- | --- | --- |
| A | `E:/work/qqtang-daoist-remake/references/image/current-20261127/01-mail-event.png` | 用户指定邮件主参考，采用暖金描边、暖纸绢对比和状态图标层级 |
| B | `E:/work/qqtang-daoist-remake/references/image/current-20261127/team-ui-v2.png` | 用户指定组队主参考，采用成员身份色级、金玉材质与红绳点缀 |
| C | `E:/work/qqtang-daoist-remake/assets/ui/spring-player-readiness-v1/host.png` | 固定项目现有门楼、赭红徽章、金边云头和红结造型 |
| D | `E:/work/qqtang-daoist-remake/assets/ui/spring-readiness-motion-v1/ready-ack.png` | 参照房间相邻反馈的云纹尺度、正视角和小尺寸笔触 |

| 成图 | 实际输入和用途 |
| --- | --- |
| [三格生成母图](master-v1.png) | A、B、C、D 实传，对齐三格门楼身份、材质和动作幅度 |
| [云尾入场](arrival.png) | A 提供金色对比、B 提供成员身份色级、C 确定门楼形状、D 提供贴近徽章的云尾尺度。从母图左格导出 |
| [双云承印](contact.png) | A 提供金色对比、B 提供成员身份色级、C 确定门楼形状、D 提供两侧短云幅度。从母图中格导出 |
| [云纹落定](settle.png) | A 提供金色对比、B 提供成员身份色级、C 确定门楼形状、D 提供下缘收束笔触。从母图右格导出 |
| [房主静态](host-still.png) | 复用 C，仅缩放并对齐到 160 像素画布，为回放末帧和减少动态效果状态 |

[实传完整提示](prompt-v1.txt) · [提交参数](submission-v1.json) · [宿主输出记录](result-v1.json) · [原稿与实传图哈希](master-v1.png.generation.json)
