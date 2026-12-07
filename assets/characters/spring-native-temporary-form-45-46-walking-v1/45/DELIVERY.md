# 轻云灯灵四向行走

`Player45.ini` 的 `walk` 使用 `object/body/body14501_walk.img`。四个方向按原生索引右、背、左、前排列，每向四帧。第一、第三帧为交替支撑的过渡步，第二、第四帧为相反的落脚步。背面单尾在四帧均落在同一侧，正面与左右视角保留其真实挂位。 [原生 IMG](body14501_walk.img) · [实尺寸分帧](native-contact.png) · [四向循环预览](walk-preview.apng)

| 方向 | 原生帧序 |
| --- | --- |
| 右 | [00](frames/00-right.png) · [01](frames/01-right.png) · [02](frames/02-right.png) · [03](frames/03-right.png) |
| 背 | [04](frames/04-back.png) · [05](frames/05-back.png) · [06](frames/06-back.png) · [07](frames/07-back.png) |
| 左 | [08](frames/08-left.png) · [09](frames/09-left.png) · [10](frames/10-left.png) · [11](frames/11-left.png) |
| 前 | [12](frames/12-front.png) · [13](frames/13-front.png) · [14](frames/14-front.png) · [15](frames/15-front.png) |

| 本次生成的原画 | 实际输入与用途 |
| --- | --- |
| [初步行走图集](walk-atlas.png) · [生成记录](walk-atlas.png.generation.json) | [现用四向站姿](../../motion-generated/transformations/avatar-45-cloud-lantern-spirit/idle-four-directions-v1.png) 提供朝向、衣饰及单尾关系，[身份母版](../../motion-generated/transformations/avatar-45-cloud-lantern-spirit/master.png) 提供灯罩、云帽和材质。成品采用每向的前两格。 |
| [反步补画图集](opposite-steps.png) · [生成记录](opposite-steps.png.generation.json) | 实际传入同两张角色原图与[初步行走图集](walk-atlas.png)，按相反的支撑脚、伸脚及同侧尾饰补出每向的后两格。 |

站姿和行走共用角色中心轴 x50。行走的四个紧窗按原生高度把鞋底抬到 y84，其余延续站姿地面 y86。16 帧的 DIMG 帧头、尺寸、挂点与其他非像素字节逐帧保留。四个方向循环预览使用 120 ms 的展示帧长，客户端播放参数来自原生配置。内置工具未披露本次实际模型或质量档位。 [逐帧裁口、来源、挂点及脚部变化](walk-evidence.json) · [隔离安装与恢复](temp-45-walk-fixture-v1/fixture-receipt.json)

执行 `python -B assets/characters/spring-native-temporary-form-45-46-walking-v1/prepare.py --role 45 --fixture --check` 可复验。实机转向、移动与变身叠层待验收。
