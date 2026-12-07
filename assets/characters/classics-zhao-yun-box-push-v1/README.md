# 赵云四向推箱与推射

赵云压低肩背、屈膝前倾，空手伸掌，另一手持原有红缨银枪。北向保留后盔、白翎和青色披风，伸掌不被枪杆遮挡。四张接触关键帧供 `box-pushed` 和 `box-shot` 共用。 [东](push-e.png) · [北](push-n.png) · [西](push-w.png) · [南](push-s.png)

每帧为 256 × 256 RGBA，地轴为 `(128, 224)`。512 × 512 图集按左上东、右上北、左下西、右下南排列。预览独立叠放项目原礼匣检查掌面接触，回放采用同向站姿、推姿和同向站姿。 [四向图集](push-atlas.png) · [掌面接触预览](push-contact-preview.png) · [东回放](e-push-preview.apng) · [北回放](n-push-preview.apng) · [西回放](w-push-preview.apng) · [南回放](s-push-preview.apng)

本次实际传入赵云四向战斗站姿，保留银甲、白翎、红缨枪和青色披风，并传入林冲推姿图集作为受力朝向、姿态和手掌接触参考。内置图像工具未披露实际模型和质量。 [赵云东](../classics-independent-battle-v1/zhao-yun/e.png) · [赵云北](../classics-independent-battle-v1/zhao-yun/n.png) · [赵云西](../classics-independent-battle-v1/zhao-yun/w.png) · [赵云南](../classics-independent-battle-v1/zhao-yun/s.png) · [林冲动作参考](../classics-lin-chong-box-push-v1/push-atlas.png)

已核对四个方向的推掌、握枪点、两脚支撑、透明留边、逐像素图集切回和三段回放。实机事件绑定、接触和装备叠层待验收。 [生成母图](master-v1.png) · [实际提示词](prompt-v1.txt) · [逐图生成回执](master-v1.png.generation.json) · [裁切登记](registration.json) · [接入清单](manifest.json)
