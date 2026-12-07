# 关羽四向推箱与推射

关羽以宽距屈膝和前倾撑住推力，一手持青龙刀，另一手伸掌接触箱体。背向画面使用背面的头巾和护肩，向前伸掌时保留胡须与手掌之间的轮廓。四张是 `box-pushed` 和 `box-shot` 共用的接触姿势。 [东](push-e.png) · [北](push-n.png) · [西](push-w.png) · [南](push-s.png)

每帧为 256 × 256 RGBA，地轴为 `(128, 224)`。512 × 512 图集依左上东、右上北、左下西、右下南编排。预览单独叠放项目原礼匣，用掌面位置查看接触；三段回放依次是同方向站姿、推姿、同方向站姿。 [四向图集](push-atlas.png) · [掌面接触预览](push-contact-preview.png) · [东回放](e-push-preview.apng) · [北回放](n-push-preview.apng) · [西回放](w-push-preview.apng) · [南回放](s-push-preview.apng)

本次实际传入关羽已用的四张战斗站姿，保留布冠、长髯、绿袍和青龙刀。一起传入林冲推姿图集，参考开掌、屈膝、接触高度和朝向。内置图像工具未披露本次实际模型或质量。 [关羽东](../classics-independent-battle-v1/guan-yu/e.png) · [关羽北](../classics-independent-battle-v1/guan-yu/n.png) · [关羽西](../classics-independent-battle-v1/guan-yu/w.png) · [关羽南](../classics-independent-battle-v1/guan-yu/s.png) · [林冲动作参考](../classics-lin-chong-box-push-v1/push-atlas.png)

已逐帧核对透明留边、足底地轴、推掌、握刀点、图集切回和三段回放。实机事件绑定、接触与装备叠层仍待验收。 [生成母图](master-v1.png) · [实际提示词](prompt-v1.txt) · [逐图生成回执](master-v1.png.generation.json) · [裁切登记](registration.json) · [接入清单](manifest.json)
