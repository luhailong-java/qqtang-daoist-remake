# 金葫胖仙四向行走

`Player46.ini` 的 `walk` 使用 `object/body/body14601_walk.img`。四个方向按右、背、左、前排列，每向四帧，绿靴依次切换支撑脚与前伸脚。葫芦曲柄、两叶和红结沿原有四向造型保留，动作中仍能辨认左右。 [原生 IMG](body14601_walk.img) · [实尺寸分帧](native-contact.png) · [四向循环预览](walk-preview.apng)

| 方向 | 原生帧序 |
| --- | --- |
| 右 | [00](frames/00-right.png) · [01](frames/01-right.png) · [02](frames/02-right.png) · [03](frames/03-right.png) |
| 背 | [04](frames/04-back.png) · [05](frames/05-back.png) · [06](frames/06-back.png) · [07](frames/07-back.png) |
| 左 | [08](frames/08-left.png) · [09](frames/09-left.png) · [10](frames/10-left.png) · [11](frames/11-left.png) |
| 前 | [12](frames/12-front.png) · [13](frames/13-front.png) · [14](frames/14-front.png) · [15](frames/15-front.png) |

| 本次生成的原画 | 实际输入与用途 |
| --- | --- |
| [初步行走图集](walk-atlas.png) · [生成记录](walk-atlas.png.generation.json) | [现用四向站姿](../../motion-generated/transformations/avatar-46-golden-gourd-sage/idle-four-directions-v1.png) 提供转向和叶片物理侧，[身份母版](../../motion-generated/transformations/avatar-46-golden-gourd-sage/master.png) 提供金葫芦质感和绿靴。成品采用每向的前两格。 |
| [反步补画图集](opposite-steps.png) · [生成记录](opposite-steps.png.generation.json) | 实际传入同两张角色原图与[初步行走图集](walk-atlas.png)，补画相反的支撑与接触帧。按独立连通人形提取，清除掉在身体轮廓外的散点。 |

站立和行走共用 x50、y77 逻辑轴。16 个原生帧位的尺寸、方向顺序、偏移和非像素字节逐帧保留。原生尺寸读回可看到前后两次支撑位置变化。循环预览使用 120 ms 的展示帧长，客户端使用原有播放参数。内置工具未披露本次实际模型或质量档位。 [逐帧裁窗与脚部变化](walk-evidence.json) · [隔离安装与恢复](temp-46-walk-fixture-v1/fixture-receipt.json)

执行 `python -B assets/characters/spring-native-temporary-form-45-46-walking-v1/prepare.py --role 46 --fixture --check` 可复验。实机转向、移动与变身叠层待验收。
