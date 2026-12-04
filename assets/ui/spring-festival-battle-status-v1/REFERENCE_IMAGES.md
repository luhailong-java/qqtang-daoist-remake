# 春节对局名单状态图标

最终原创 3 列 2 行状态图集派生五张 96×96 真透明图标。运行文案配合图标，供玩家识别状态。生成第一版前，我查看并按顺序传入下列三张参考。第一版图集的 Alpha 下限为 127，保留为绘稿记录。 [第一版提示词](prompt-v1.txt) · [实际提交](submission-v1.json) · [回执](result-v1.json)

| 图号 | 实际传入的绝对路径 | 本次使用内容 |
| --- | --- | --- |
| 1 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-pause-v1/wait.png` | 金边、春节朱结、玉釉与极简金色符号。 |
| 2 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/room-states/companion-ai.png` | 原创 Q 版房间道具图的暖白阴影、布结、边缘厚度与小尺寸轮廓。 |
| 3 | `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v2/controls/jade-primary.png` | 深玉绿、温和哑金压边和低对比纹理。 |

| 成图 | 状态语义与对应参考用途 |
| --- | --- |
| `trapped.png` | 被困。图 1 提供朱色结和金玉搭配，图 2 提供圆轮廓的简化方式，图 3 提供玉色。 |
| `respawn.png` | 待复活。图 1 的等待语义、哑金重边与亮色内芯用于独立沙漏，图 2 提供浅色阴影，图 3 提供深玉色。 |
| `departed.png` | 离场。图 1 提供道家金属符牌的材质，图 2 提供小轮廓的层次，图 3 提供安静的蓝绿色谱。 |
| `carrying.png` | 携包。图 1 提供朱结，图 2 提供暖白、短结布褶和轮廓，图 3 提供压低高光的材质处理。 |
| `active.png` | 在场。图 1 提供金边与醒目内符，图 2 提供轮廓厚度和少量朱红，图 3 提供饱和深玉底。 |

制作第二版前，我查看并实际传入 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-battle-status-v1/master-v1.png` 作为待去底图集，再传入上表图 1、图 2 作为项目真透明边示例。第二版原图为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-battle-status-v1/master-v2.png`，沿用第一版五张绘画的造型与配色，确保每格周围的空白像素有真实 Alpha。内置工具在两次调用均未披露模型和画质。 [第二版提示词](prompt-v2.txt) · [实际提交](submission-v2.json) · [回执](result-v2.json)

技术检查覆盖真透明 RGBA、确定性重导出、图集透明边与约 22 像素显示。美术验收待确认。 [第一版记录](master-v1.png.generation.json) · [第二版记录](master-v2.png.generation.json) · [尺寸预览](scale-preview.png) · [哈希与裁切清单](manifest.json)
