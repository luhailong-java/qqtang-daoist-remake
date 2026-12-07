# 如意芝灵四向行走

固定 `Player43.ini` 绑定 `object/body/body14301_walk.img`。右、背、左、前各四帧，交替抬起并前伸左右鞋。红穗在右、背、前三个视角沿固定物理侧可见，左向由如意盖遮挡。全套保留大伞盖、玉云纹和金边短靴。 [原生行走资源](body14301_walk.img) · [实尺寸深浅底](native-contact.png) · [四向循环预览](walk-preview.apng)

| 方向 | 原生帧序 |
| --- | --- |
| 右 | [00](frames/00-right.png) · [01](frames/01-right.png) · [02](frames/02-right.png) · [03](frames/03-right.png) |
| 背 | [04](frames/04-back.png) · [05](frames/05-back.png) · [06](frames/06-back.png) · [07](frames/07-back.png) |
| 左 | [08](frames/08-left.png) · [09](frames/09-left.png) · [10](frames/10-left.png) · [11](frames/11-left.png) |
| 前 | [12](frames/12-front.png) · [13](frames/13-front.png) · [14](frames/14-front.png) · [15](frames/15-front.png) |

| 本次实际生成的原图 | 实际输入与用途 |
| --- | --- |
| [第一组步态](first-steps.png) · [生成记录](first-steps.png.generation.json) | 实传[现用四向站姿身份母图](../../native-transformation-standing-second-v1/lingzhi-compact-master.png)提供玉盖、红穗与角色方向，再以[原生正面站姿](../../native-transformation-standing-second-v1/43/stand-03.png)核对实尺寸比例。用作每向第 1、2 帧。 |
| [第二组步态](opposite-steps.png) · [生成记录](opposite-steps.png.generation.json) | 实传同两张角色原画，绘制每向第 3、4 帧，另一只鞋抬起与落地。 |

行走沿用站姿的地面 y80，每向的横向脚轴在四帧里固定。保留 16 个原生帧的尺寸、挂点、原生顺序和非像素容器字节。原创造型的伞盖、手臂和两只鞋形成更清楚的留空，新画面的 A32 可见面积为固定源的约 66%–78%。内置图像工具未披露实际模型和质量。循环预览使用 120 ms 展示帧长。 [逐帧裁窗与原生绑定证据](walk-evidence.json) · [隔离安装、重复应用和恢复回执](temp-43-walk-fixture-v1/fixture-receipt.json)

执行 `python -B assets/native-client-characters/player-pilot-v1/native-transformation-walking-42-43-v1/prepare.py --role 43 --fixture --check` 可复验。变身触发及实机装备叠层待验收。
