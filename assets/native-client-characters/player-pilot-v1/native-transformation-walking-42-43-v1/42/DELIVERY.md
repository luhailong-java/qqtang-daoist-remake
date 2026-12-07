# 墨角灵狸四向行走

固定 `Player42.ini` 绑定 `object/body/body14201_walk.img`，按右、背、左、前四个朝向，每向依次播放两组交替支撑与触地。云纹单尾在侧面始终顺向身后，前后视图分别维持尾部的实际侧别。玉角、墨色毛尖与前襟随朝向使用对应独立画稿。 [原生行走资源](body14201_walk.img) · [实尺寸深浅底](native-contact.png) · [四向循环预览](walk-preview.apng)

| 方向 | 原生帧序 |
| --- | --- |
| 右 | [00](frames/00-right.png) · [01](frames/01-right.png) · [02](frames/02-right.png) · [03](frames/03-right.png) |
| 背 | [04](frames/04-back.png) · [05](frames/05-back.png) · [06](frames/06-back.png) · [07](frames/07-back.png) |
| 左 | [08](frames/08-left.png) · [09](frames/09-left.png) · [10](frames/10-left.png) · [11](frames/11-left.png) |
| 前 | [12](frames/12-front.png) · [13](frames/13-front.png) · [14](frames/14-front.png) · [15](frames/15-front.png) |

| 本次实际生成的原图 | 实际输入与用途 |
| --- | --- |
| [第一组步态](first-steps.png) · [生成记录](first-steps.png.generation.json) | 实传[现用站姿四向身份母图](../../native-transformation-standing-second-v1/ink-fox-compact-master.png)维持朝向、单尾和服饰，同时传入[原生正面站姿](../../native-transformation-standing-second-v1/42/stand-03.png)核对实尺寸体型。用作每向第 1、2 帧。 |
| [第二组步态](opposite-steps.png) · [生成记录](opposite-steps.png.generation.json) | 实传相同的四向母图与原生正面站姿，绘制每向第 3、4 帧，换脚支撑和触地。 |

每向共用脚轴横坐标。背面原窗底缘随帧落在 y72–76，鞋底按其可用原生窗口登记。容器头、16 个原生位置的尺寸、挂点及其余非像素字节通过原生读回。内置图像工具未披露对应实际模型和质量。播放预览使用 120 ms 展示帧长。 [逐帧裁窗与原生绑定证据](walk-evidence.json) · [隔离安装、重复应用和恢复回执](temp-42-walk-fixture-v1/fixture-receipt.json)

执行 `python -B assets/native-client-characters/player-pilot-v1/native-transformation-walking-42-43-v1/prepare.py --role 42 --fixture --check` 可复验。变身触发和实机叠层待验收。
