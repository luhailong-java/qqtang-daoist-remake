# 翠兰灵盏的四级和七级动作

原生 Pet25052 的四级和七级分别登记为 Model 85 与 Model 86。小灵兰以圆润玉芽、短叶和素面瓷盏识别。成体抽出深青垂叶和桃色花苞，器沿增添暖金与云纹。盏座随原生悬浮轨迹移动，叶尖和瓷盏的运动互有先后。

| 原生模型 | 动作用途 | 原生预览 |
| --- | --- | --- |
| 85 四级 | 悬停时短叶轻摆，移动时叶尖先随风偏转。 | [悬停](85/stand/contact.png) · [移动](85/walk/contact.png) |
| 86 七级 | 成体左右飞叶错拍展开，花苞、叶端和盏底有独立的视觉重心。 | [悬停](86/stand/contact.png) · [移动](86/walk/contact.png) |

Built-in ImageGen 实际上传了莲座项目原画参考青瓷釉面和描金云沿，也上传了青芽兔成体四向图参考芽叶质感与游戏视角。[莲座参考](../../items/surroundings/icons/2380-seven-colour-lotus-seat.png) · [青芽兔参考](../spring-native-pet-growth-jade-shoot-hare-v1/74/walk/contact.png) · [原始透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

四条原生路径共 96 个帧位。正、东、北角度独立作画，西向按原生侧向规则装配。保留每帧的绘制坐标、主体窗、低透明地影和复帧关系。已在独立试装目录通过安装、重复安装、逐帧读回和字节还原。召唤和成长播放待实机验收。[逐帧记录](overlay/art-evidence.json) · [装配清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-orchid-v1/prepare.py --check
```
