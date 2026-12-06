# 春节房间准备反馈

队伍列表里可准备的真人队员收到「准备」或「取消准备」状态后，相应玉勾牌或靛青沙漏牌外侧闪现两拍彩绢，最终停在对应原画。房间文字读取真实状态。减少动态效果时可直接显示末帧。

| 状态 | 动图时序 | 停留帧 |
| --- | --- | --- |
| 准备 | 原未准备 85 ms、朱砂绢展开 95 ms、收拢 85 ms、已准备 120 ms | `ready-still.png` |
| 取消准备 | 原已准备 85 ms、靛青绢回弹 90 ms、收拢 75 ms、未准备 120 ms | `not-ready-still.png` |

六张透明帧均为 160 × 160，中心 `(80, 80)`。帧中央保留 128 × 128 原牌面像素位置。图集为 480 × 320，可按清单直接回切。按房间已有 19 像素牌面显示时使用 24 像素整帧，动效占用两侧各约 2.4 像素。两段时序为离线审看节拍，运行接入与正式节拍待验。

[准备动图](ready-preview.apng) · [取消准备动图](cancel-preview.apng) · [390 像素深浅底对照](scale-preview.png) · [图集](readiness-atlas.png) · [切片清单与哈希](manifest.json) · [逐图实际参考](REFERENCE_IMAGES.md)

```sh
python -B assets/ui/spring-readiness-motion-v1/prepare.py --check
```
