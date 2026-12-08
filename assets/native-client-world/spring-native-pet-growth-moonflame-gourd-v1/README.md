# 月焰灵葫的四级和七级动作

原生 Pet25058 的四级和七级分别登记为 Model 97 与 Model 98。幼体是扁长的青焰种子，中心的一丁点暖芯逐帧可辨。成体展开为更宽的青釉葫体，头顶双焰和背后素绢结独立起伏，保持原生悬空高度。

| 原生模型 | 动作用途 | 原生预览 |
| --- | --- | --- |
| 97 四级 | 火冠先向两侧弯曲，移动时尾焰延迟摆回。 | [悬停](97/stand/contact.png) · [移动](97/walk/contact.png) |
| 98 七级 | 成体的双焰、侧鳍和绢尾采用错位节拍。 | [悬停](98/stand/contact.png) · [移动](98/walk/contact.png) |

Built-in ImageGen 实际上传了光焰灵原画参考透明火种的明暗层次，也上传了朱葫节灯原画参考葫体形态和暖金配色。[光焰灵参考](../../items/petcards/icons/28017-light-flame-spirit-card.png) · [朱葫节灯参考](../../items/eye-adornments/icons/4421-red-gourd-festival-lantern.png) · [原始透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

四条原生路径共 96 个帧位。三角度独立作画，西向按原生侧向规则装配。主体的实色窗与独立低透明地影均依照原生逐帧摆放。隔离安装、重复安装、逐帧读回和字节还原已通过。召唤和成长播放待实机验收。[逐帧记录](overlay/art-evidence.json) · [装配清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-moonflame-gourd-v1/prepare.py --check
```
